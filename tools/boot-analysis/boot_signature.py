"""Read-only Android legacy BootSignature envelope and embedded-key verification.

Based on the public AOSP verified boot ASN.1 schema and BootSignature.java.
Does NOT sign, modify, extract keys, establish OEM trust, or authorize boot.
Optional cryptography dependency for RSA/SHA-256 verification.
"""
import hashlib

MAX_DER = 64 * 1024
RSA_SHA256 = bytes.fromhex("2a864886f70d01010b")


def tlv(data, start, limit):
    if not 0 <= start < limit <= len(data) or start + 2 > limit:
        raise ValueError("truncated DER")
    tag, length = data[start:start+2]
    cursor = start + 2
    if tag & 0x1f == 0x1f:
        raise ValueError("unsupported DER tag")
    if length & 0x80:
        n = length & 0x7f
        if not 1 <= n <= 4 or cursor + n > limit or data[cursor] == 0:
            raise ValueError("invalid DER length")
        length = int.from_bytes(data[cursor:cursor+n], "big")
        cursor += n
        if length < 128:
            raise ValueError("nonminimal DER length")
    end = cursor + length
    if end > limit:
        raise ValueError("DER item exceeds enclosing range")
    return (tag, start, cursor, end)


def items(data, parent):
    _, _, pos, end = parent
    result = []
    while pos < end:
        if len(result) >= 16:
            raise ValueError("too many envelope fields")
        item = tlv(data, pos, end)
        result.append(item)
        pos = item[3]
    return result


def value(data, item):
    return data[item[2]:item[3]]


def encoding(data, item):
    return data[item[1]:item[3]]


def uint(data, item):
    v = value(data, item)
    if item[0] != 2 or not 1 <= len(v) <= 8 or v[0] & 0x80:
        raise ValueError("invalid DER unsigned integer")
    if len(v) > 1 and v[0] == 0 and v[1] < 0x80:
        raise ValueError("nonminimal DER integer")
    return int.from_bytes(v, "big")


def inspect(data, aligned_end, capacity, target, verify_crypto=True):
    if not 0 < aligned_end < capacity <= len(data):
        raise ValueError("invalid image/signature range")
    if target not in ("/boot", "/recovery", "/laf"):
        raise ValueError("unsupported target label")
    der = data[aligned_end:min(capacity, aligned_end + MAX_DER)]
    outer = tlv(der, 0, len(der))
    if outer[0] != 0x30:
        raise ValueError("BootSignature SEQUENCE not found")
    fields = items(der, outer)
    if [x[0] for x in fields] != [2, 0x30, 0x30, 0x30, 4]:
        raise ValueError("unexpected BootSignature schema")
    version = uint(der, fields[0])
    attrs = items(der, fields[3])
    if version != 1 or [x[0] for x in attrs] != [0x13, 2]:
        raise ValueError("unsupported BootSignature attributes")
    if value(der, attrs[0]) != target.encode("ascii") or uint(der, attrs[1]) != aligned_end:
        raise ValueError("BootSignature target/length mismatch")
    algorithm = items(der, fields[2])
    if not algorithm or algorithm[0][0] != 6 or len(algorithm) > 2:
        raise ValueError("invalid algorithm identifier")
    if len(algorithm) == 2 and (algorithm[1][0] != 5 or value(der, algorithm[1])):
        raise ValueError("unsupported algorithm parameters")
    oid = value(der, algorithm[0])
    cert_der = encoding(der, fields[1])
    signature = value(der, fields[4])
    result = {
        "format_version": version, "target": target,
        "authenticated_length": aligned_end, "envelope_bytes": outer[3],
        "certificate_sha256": hashlib.sha256(cert_der).hexdigest(),
        "signature_bytes": len(signature),
        "algorithm": "SHA256_RSA_PKCS1_V1_5" if oid == RSA_SHA256 else "UNSUPPORTED",
        "additional_nonzero_span": len(data[aligned_end+outer[3]:capacity].rstrip(b"\0")),
        "embedded_key_verification": "NOT_EXERCISED",
        "oem_trust": "NOT_VERIFIED", "boot_authorized": False,
    }
    if oid != RSA_SHA256:
        result["embedded_key_verification"] = "UNSUPPORTED_ALGORITHM"
    elif verify_crypto:
        try:
            from cryptography import x509
            from cryptography.exceptions import InvalidSignature
            from cryptography.hazmat.primitives import hashes
            from cryptography.hazmat.primitives.asymmetric import padding, rsa
        except ImportError:
            result["embedded_key_verification"] = "DEPENDENCY_MISSING"
            return result
        cert = x509.load_der_x509_certificate(cert_der)
        key = cert.public_key()
        if not isinstance(key, rsa.RSAPublicKey):
            raise ValueError("certificate key is not RSA")
        result["key_bits"] = key.key_size
        try:
            key.verify(signature, data[:aligned_end] + encoding(der, fields[3]),
                       padding.PKCS1v15(), hashes.SHA256())
            result["embedded_key_verification"] = "VALID"
        except InvalidSignature:
            result["embedded_key_verification"] = "INVALID"
    return result
