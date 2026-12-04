# Firmware matrix
A / 2026-12-04. Catalog observations only; no KDZ bytes acquired. Catalog hash is a 32-hex mirror value interpreted as MD5, not an authenticated manufacturer signature.
| Model/build | Catalog source | Catalog hash | Status |
|---|---|---|---|
| X800L10h Android 7 | https://lg-firmwares.com/downloads-file/13394/X800L10h_00_0202 | c926dececa7b507a979eedaac084c7a5 | BLOCKED: bytes absent |
| X800L20j Android 8 | https://lg-firmwares.com/downloads-file/19809/X800L20j_00_0426 | a9f1cd16444bf6851111603daf442c3b | BLOCKED: bytes absent |
| X800L20a, 20f | https://lg-firmwares.com/lg-mx800l-firmwares/ | unknown | catalog candidates |
| X800K | https://lg-firmwares.com/ | unknown | comparison only |
| H970 | https://lg-firmwares.com/ | unknown | comparison only |
| L-01J | exact image not established | unknown | comparison only |
| V20 / G5 / G6 | exact build not selected | unknown | comparison only |
10h is earliest located listing, not proven launch firmware. 20j matches the observed software label, not necessarily byte-identical to device partitions. Download availability and integrity unverified. No SHA-256 asserted.

## Extractor source lock (research dependency, not ROM manifest)
- Primary candidate: [nuloperrito/KDZTool](https://github.com/nuloperrito/KDZTool/tree/351ad212458fd1b9599f0dd9cb829b271275f7d4), main, 351ad212458fd1b9599f0dd9cb829b271275f7d4, MIT license verified from LICENSE. README and main.cpp inspected: extract mode supports metadata and partition reconstruction; keep full data verification enabled. C++17, CMake, zlib, zstd. Not built or run on Q8 KDZ.
- Independent comparison: [lun3ux/kdztools](https://github.com/lun3ux/kdztools/tree/89060d66a6202e9701639cee905dbaaf3de659f0), main, 89060d66a6202e9701639cee905dbaaf3de659f0, GPL-3.0-or-later script notices verified; not vendored or executed. README and parser excerpts inspected.
- [ganixdev/Kdzextractor](https://github.com/ganixdev/Kdzextractor/tree/600c49114ffb518cbdf8f6e9eb51caef95660ed9), linux, 600c49114ffb518cbdf8f6e9eb51caef95660ed9; license and implementation pending, not a dependency.

Acquire 10h and 20j locally first. Record exact URL, byte count, independently sourced hash where available, local SHA-256, acquisition date and extractor commit. Store originals read-only outside the repository. Do not publish binaries or complete metadata. Match internal model and software label, compare per-LUN layout, preserve uncertainty. Catalog hash alone does not establish origin, signing or downgrade safety.

## S2 follow-up: alternate catalogues (not verified bytes)
- [romdevelopers X800L index](https://romdevelopers.com/index.php?a=downloads&b=folder&id=23889) lists both builds but duplicates and inconsistent displayed sizes (some 2.98 GB for all builds). Not an independent integrity authority.
- [Firmware Drive](https://firmwaredrive.com/folders/44715) and [LGStockROM](https://lgstockrom.com/lg-q8-x800l/) list a 10h ZIP and 20a ZIP. Wrapper archives and included installers are untrusted; only exact KDZ payload is relevant.
- [azROM](https://azrom.net/stock-rom-lg-q8-x800k-x800l-official-firmware/) lists both LGT builds but is a sales site; no public direct file confirmed. No payment or access-control bypass attempted.
- Canonical catalogue lists 10h on 2018-03-15 and 20j on 2019-06-20; listed sizes 2.76/2.52 GiB. Prior MD5 candidates reconfirmed. Original files still unavailable.
