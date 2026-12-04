# S4 handoff

Base 5630d137f0840e175a5a0065be1259c64c4ffa01; preserve S3. X800L20j live reference; X800L20a closer static reference, not downgrade target.

| Session | Local or public inputs | Next decision |
|---|---|---|
| A | extracted/, firmware-public-inventory.json, comparison/boot-v2/boot-diff.json | 48/51 changed, geometry unchanged; analyze Oreo boot chain separately. Signature/fuse/install BLOCKED. |
| B | boot-analysis/4.boot-dtbs/, comparison/boot-v2/dts/, boot-sections/4.boot/kernel-uncompressed.bin | ES9218 GPIO controller stable; panel/CPR/charger differences. 20a IKCONFIG absent, board selection unresolved. Port on pinned 4.4.302 candidate. |
| C | WSL system tree, comparison/vendor/system-file-inventory-complete.json, vendor-diff.json, details.json, upstream.json | Oreo vendor layout, ELF and VINTF; resolve Android 15 symbol/namespaces; no blanket V20 blobs. |
| D | WSL system-tree/vendor/etc audio XML/ACDB, vendor/lib*/hw/audio.primary.msm8996.so, audio-diff.json | 20a platform/policy match captured 20j; mixer DMIC delta. Q8 ACDB differs from V20. S2 runtime remains authority. |
| E | S3 extractor, S4 comparison tools/tests, SHA256SUMS, REPORT_SHA256SUMS, local S4_SHA256SUMS | Full S3 pipeline actual 20a EXIT 0; nine synthetic tests, four real HAL readelf comparisons pass. No CI firmware redistribution. |

[Local paths](../../docs/STOCK_FIRMWARE_OREO.md). Use relative path plus firmware SHA; never publish raw firmware/config/logs.

## Reproduction
WSL Linux, Python >=3.11, debugfs, readelf, liblz4.so.1, optional dtc. Exact pinned A/KDZTool/upstream checkouts. New output paths; original S3 untouched.
    python3 tools/firmware/s3_reproduce.py --help
Use X800L20a KDZ, --build X800L20a, --md5 aec1349bc737ecaf46714c1986e62275, --sha256 ccbc51bd8a3db3b7b2b0df2f0dc212255417e976b09c1c29cdaba80c3075314d, --system-tree <new native WSL tree> and required extractor/A-tools options.
    python3 tools/firmware/s4_boot_compare.py <10h-S3> <20a-S4> <20a-S4>/comparison/boot-v2 --dtc <dtc> --dtc-lib <libdir>
    python3 tools/firmware/s4_vendor_compare.py <10h-S3> <20a-S4> <20a-S4>/comparison/vendor --s1 <S1-raw-logs>
    python3 tools/firmware/s4_upstream_compare.py <pinned-upstream-checkouts> <20a-S4> <20a-S4>/comparison/upstream.json
    python3 tools/firmware/s4_finalize_details.py <10h-S3> <20a-S4> <S1-raw-logs> <20a-S4>/comparison/details.json
    python3 -m unittest discover -s tools/firmware -p test_s4_compare.py -v
The board matcher accepts single two-cell msm-id and board-id only. Unsupported layouts fail closed. Tests local, not CI. 20j extraction requires exact KDZ and hash. No device interaction or actual port.
