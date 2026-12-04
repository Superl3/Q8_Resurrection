# Offline firmware acquisition and inspection
No device interfaces. Keep all firmware and extracted files outside the repo. Run tools in an isolated unprivileged workspace without connected devices or network access when processing untrusted images.
 
1. Record acquisition provenance and SHA-256 independently (e.g. sha256sum). 
2. Run python3 tools/firmware/kdz.py /local/X800L20j_00_0426.kdz --catalog X800L20j_00_0426.kdz --expected-sha256 YOUR_RECORDED_HASH. Optional --extract-dz /local/new.dz extracts the embedded DZ only, exclusive creation; V1/V2 only.
3. For full partition reconstruction use the pinned KDZTool source in FIRMWARE_MATRIX; clone and checkout the full SHA in a network-enabled host, review/build separately with CMake. Use extract mode only, full verification enabled, a new isolated output directory. Command from upstream README: kdz-tool extract /local/stock.kdz -d /local/new-output. No repack. This external tool is not validated on actual Q8 firmware.
4. python3 tools/firmware/dz_metadata.py /local/10h/metadata.json /local/20j/metadata.json reports selected fields and rollback metadata relationship only.
5. See ../boot-analysis/README.md. Never publish originals, extracted images, complete metadata, or device identifiers.

The in-repo parser is independent V1/V2 container inventory and embedded DZ extraction, not a full DZ decompressor; it fails closed on unsupported header types. Local hash matching is integrity, not OEM authenticity. No extraction or external build on real KDZ has been exercised.
