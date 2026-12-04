# F experimental X800L DTS source candidate

GPL-2.0 source candidate from the exact public historical ANNA source commit in source-blobs.json, adapted to pinned LineageOS 4.4.302. Retains source copyright notices. Not the exact OEM X800L20a source or a reviewed hardware patch. Included in the W1 offline development series; not an approved installation input.

Eight historical board candidates compile with the pinned kernel DTC; all match a 20a SoC/board tuple. Existing audio gate rejects all eight on pin and GPIO provider path differences; panel and power differences remain. No gate override, live board selection, boot or flash authorization.

Changes: include 4.4 MTP common, reuse 4.4 common-camera cleanup, normalize the TLMM and PCIe unit address spelling, move battery data to the 4.4 vendor node without modifying numerical settings, attach the existing anna ES9218 phandle contract, and relocate source into anna/x800l with adjusted relative include paths. Historical panel, charger, and battery values are not approved merely because compilation succeeds. Review against 20a and 20j evidence, including every charger/CPR/panel change, before applying this as the reviewed hardware patch. No proprietary stock payloads in this patch.


## Reproduce isolated Kbuild control

Use the single W1 recipe in [docs/BUILD.md](../../../docs/BUILD.md):

    bash tools/kernel/build_kernel.sh dap "$KERNEL" "$NEW_OUT" "$CLANG" "$GCC64" "$GCC32" vmlinux

The script applies the ordered kernel/anna/series and merges the real ANNA fragments in a clean downstream checkout. The resulting ELF and candidate DTBs are for development only. The original F candidate fails at the panel link stage; W2 adds the real panel/codec/pin corrections separately. See W1-BUILD.md for the actually verified W1+W2 composition.

### Historical F v2 result
Hardware candidate fragment resolves Kconfig and builds all eight DTBs with identical SHA-256 values. Final vmlinux link fails on board-specific panel power/reset/shutdown/on/off symbols. Do not treat these DTBs as installable or enable foreign display board macros. See reports/integration/F-FINAL.md for evidence and review requirements.
