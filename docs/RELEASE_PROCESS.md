# Release process (proposal)

No release at E stage. M reviews A/B/C/D/F interface contracts and source licenses; F assembles an immutable manifest and privately verifies extracted blobs. A establishes approved recovery/install route. Build on trusted local Linux, capture exact commit, manifest SHA256, clean source state, toolchain and commands, logs and artifact SHA256. Retain raw logs and images locally; upload only approved sanitized metadata. Do not publish ROM/vendor packages until rights and signing/release policy reviewed. T alone performs approved device tests; BOOT-01 and required audio/power/peripheral criteria must have actual evidence. Successful build is BUILD_VERIFIED only; no flashing, unlock or device actions authorized by this document. M must explicitly approve final release.


W1: compile-only product lineage_anna_dev and local droid/module outputs are expressly excluded from installation/release. Use tools/build/release-build.sh with the existing approved immutable manifest and lineage_anna release product; it is not the development entrypoint. No device authorization follows from a build or DT check.
