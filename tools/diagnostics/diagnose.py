#!/usr/bin/env python3
"""Offline only. Summaries never output raw device log lines."""
import argparse
import hashlib
import json
import re
import stat
import zipfile
from pathlib import Path, PurePosixPath

SHA = re.compile(r"[0-9a-f]{64}")
LIMIT = 256 * 1024 * 1024

def digest(data):
    return hashlib.sha256(data).hexdigest()

def verify(path, expected):
    if not SHA.fullmatch(expected):
        raise ValueError("expected archive SHA256 required")
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    if h.hexdigest() != expected:
        raise ValueError("archive hash mismatch")
    with zipfile.ZipFile(path) as z:
        infos = z.infolist()
        names = [i.filename for i in infos]
        if len(names) != len(set(names)) or sum(i.file_size for i in infos) > LIMIT:
            raise ValueError("duplicate entries or archive exceeds size limit")
        for i in infos:
            p = PurePosixPath(i.filename)
            if p.is_absolute() or ".." in p.parts or "\\" in i.filename or stat.S_ISLNK(i.external_attr >> 16):
                raise ValueError("unsafe ZIP member")
        if z.testzip() is not None:
            raise ValueError("ZIP CRC failed")
        manifests = [n for n in names if PurePosixPath(n).name == "manifest.json"]
        if len(manifests) != 1:
            raise ValueError("expected exactly one manifest.json")
        manifest = json.loads(z.read(manifests[0]))
        records = manifest.get("records", manifest.get("probes"))
        if not isinstance(records, list) or not records:
            raise ValueError("unsupported S manifest schema; request exact schema")
        parent = PurePosixPath(manifests[0]).parent
        checked = set()
        for record in records:
            raw = record.get("log") or record.get("path") or record.get("log_path") or record.get("file")
            sha = record.get("sha256")
            if not isinstance(raw, str) or not isinstance(sha, str) or not SHA.fullmatch(sha):
                raise ValueError("unsupported/missing per-probe path or SHA256")
            member = PurePosixPath(raw)
            if member.is_absolute() or ".." in member.parts or "\\" in raw:
                raise ValueError("unsafe probe path")
            name = str(parent / member)
            if name in checked or name not in names or digest(z.read(name)) != sha:
                raise ValueError("missing, duplicate or mismatched member")
            checked.add(name)
        unchecked = [n for n in names if "/raw_logs/" in "/" + n and not n.endswith("/") and n not in checked]
        if unchecked:
            raise ValueError("unlisted raw log members")
    return {"status": "STATIC_VERIFIED", "archive_sha256": expected, "verified_members": len(checked),
            "scope": "archive CRC and listed probe hashes, not device or authenticity verification"}

def audio(text):
    rates = sorted(set(int(x) for x in re.findall(r"(?im)^\s*(?:sample rate|sampling rate|rate)\s*[:=]\s*(\d+)", text)))
    return {"reported_rates_hz": rates,
            "direct_mentions": len(re.findall(r"\bDIRECT\b", text)),
            "standby_mentions": len(re.findall(r"\bstandby\b", text, re.I)),
            "wired_headphone_mentions": len(re.findall(r"WIRED_HEADPHONE", text)),
            "closed_pcm_mentions": len(re.findall(r"(?im)^\s*closed\s*$", text)),
            "scope": "text observations only; thread activity, route and PCM clock require independent correlation"}

def failure(text):
    pattern = re.compile(r"(?i)(fatal error:|(?:^|\s)error:|undefined reference|FAILED:|ninja: error|killed process|out of memory)")
    hit = next(((i, l) for i, l in enumerate(text.splitlines(), 1) if pattern.search(l)), None)
    if not hit:
        return {"status": "BLOCKED", "first_match": None, "scope": "heuristic; inspect local raw log"}
    i, line = hit
    normalized = re.sub(r"\s+", " ", line.strip())
    return {"status": "BLOCKED", "line": i, "signature_sha256": digest(normalized.encode()),
            "scope": "first matching diagnostic, not proven root cause; inspect local raw log"}

def compare(a, b):
    keys = ("model", "workload", "duration_s", "screen_state", "dac_state", "input_rate_hz")
    if any(k not in a or k not in b or a[k] != b[k] for k in keys):
        raise ValueError("incomparable metadata")
    changes = {}
    for k in ("latency_ms", "ram_used_kib", "mean_power_mw", "mean_temp_c"):
        if k in a and k in b and type(a[k]) in (int, float) and type(b[k]) in (int, float):
            changes[k] = b[k] - a[k]
    if not changes:
        raise ValueError("no comparable numeric metrics")
    return {"scope": "arithmetic comparison only", "delta_custom_minus_stock": changes}

def privacy(text):
    patterns = {"email": r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b",
                "mac": r"\b(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}\b",
                "imei_candidate": r"\b[0-9]{15}\b",
                "identifier_field": r"(?im)^\s*(?:serial(?:no|number)?|android_id|imei|imsi|ssid)\s*[:=]",
                "private_path": r"(?i)(?:/data/(?:user|data|media)/|[A-Z]:\\Users\\)",
                "private_key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----"}
    return {"matches": {k: len(re.findall(p, text)) for k, p in patterns.items()},
            "scope": "heuristic only; never authorizes public release"}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["verify", "audio", "failure", "compare", "privacy"])
    ap.add_argument("input", type=Path)
    ap.add_argument("other", nargs="?")
    args = ap.parse_args()
    try:
        if args.mode == "verify":
            result = verify(args.input, args.other or "")
        elif args.mode == "compare":
            result = compare(json.loads(args.input.read_text()), json.loads(Path(args.other).read_text()))
        else:
            result = globals()[args.mode](args.input.read_text(errors="replace"))
        print(json.dumps(result, indent=2))
    except (ValueError, OSError, TypeError, KeyError, zipfile.BadZipFile) as e:
        print(json.dumps({"status": "BLOCKED", "reason": str(e)}))
        raise SystemExit(2)
