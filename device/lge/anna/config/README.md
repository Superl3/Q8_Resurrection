# Build gates
Status: BLOCKED. The three reviewed contract files are intentionally absent, not dummy configs.

* board-verified.mk: M-reviewed A/B/C/D board settings; GPT/KDZ sizes and units, layout, boot header/offset/cmdline/DTB, kernel target, recovery fstab, SELinux, VINTF, shipping API/FCM, encryption and update strategy. Set all required BoardConfig variables; never use V20 defaults as placeholders. Establish actual non-A/B status and logical vendor layout before enabling OTA.
* product-verified.mk: reviewed source HAL modules, firmware, init/ueventd, package list, namespaces, permission XMLs, stock-calibration-derived files, vendor makefiles and compatible system/vendor linker namespaces. Use AOSP/Lineage source-built audio HAL as preferred path; integrate D's real DAC interface. Do not package the audited stock primary HAL simultaneously.

The build gate is not proof of review or safety; M must review the actual changes and provenance. No bypass variable. A separate E/F reproducible build and T device gate remain required.

* audio-verified.mk: review record and actual D source patch integration; set ANNA_DAC_PLUGIN_INCLUDE_DIR and ANNA_DAC_SEPOLICY_MK. See ../audio/README.md; required mixer and other files must be real. Do not activate raw upstream gain/mode controls or unverified paths. The contract is checked by BoardConfig, not a magic bypass flag.

S2/D reconciliation: audio-verified.mk must explicitly set ANNA_DAC_BRINGUP := true, ANNA_DAC_PLUGIN_INCLUDE_DIR := device/lge/anna/audio/verified, ANNA_DAC_SEPOLICY_MK to D/M-reviewed patched policy. D review.json and generated dac_plugin.h plus audited policy bytes must exist. Run D's audit and port preparation prior to build. C's board/product makefiles are the only package/config wiring; do not also include D's alternate fragments. Upstream DAC panel remains deferred.

## W1 development product

The separate lineage_anna_dev product uses real source modules independently of the release gate. W5 provides actual board-development.mk and product-development.mk (plus optional audio-development.mk) as source configuration. The full droid target needs the actual board/product inputs; graph and targeted audio source compile are not installation approval. W4 source replay provides the guarded CAF header; development does not require the old D dac_plugin.h or review.json. Runtime XML and ACDB are required when including audio/product.mk and must be genuine private inputs. Keep all existing lineage_anna release contracts; no release flags invented.
