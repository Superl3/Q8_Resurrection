# W4 — ESS Audio Correctness

**Verdict: PARTIAL — STATIC_VERIFIED for the exercised CAF functions and W1 source-only Make contract; Android integration BLOCKED. No installation authorization.**

Development base: `d230a48c569d28e6715d0af0188471b55a0ba300`; R1 audit: `def568d28ae9a4bd1f7451cab98d070db901d33f`, PR #11. Branch `rework/w4-audio`. No main or integration branch merge, no physical device access, partition writes, reset, or boot-chain modifications.

## R1-A01 — backend index and FE/BE format

Actual original pinned CAF `platform_get_backend_index` and `platform_set_codec_backend_cfg` were compiled together against a trace-only mixer. Reproduced the R1 compound tag returning 0 and programming SLIM_0_RX / S24_3LE. The corrected exact sound-device/tag/interface tuple returns HEADPHONE_BACKEND (3), selects SLIM_6_RX controls and padded S24_LE for a packed 24-bit FE. The suffix and interface are preserved; other native/DSD tags are not collapsed. Reject unexpected control names. Track container changes even at unchanged bit width; injected format/rate write failures do not update the corresponding cache. ESS backend-setting errors now reach the CAF routing caller through the per-device error field.

The actual setter's trace exercises 48→96→192→48 and a same-width packed/padded switch. The mixer is mocked; no actual DSP repack, clock, or FE/BE transport claim is made. Full platform negotiation and DSP conversion still need Android and hardware tests.

## R1-A02 — one route owner, endpoint lifecycle

CAF now owns route selection, selected and applied endpoint states, shared-backend nested routing depth, and cleanup. The LGE amplifier is preference-only; neither it nor the existing DAC service writes route controls directly. Preparation occurs before backend negotiation and at endpoint enable, so an internal enable does not depend on amplifier set_output_devices. Temporary refcount zero in a routing transaction does not clear the backend mapping. Last close outside a transaction restores the bypass mapping. Reset uses the actually applied endpoint path. Allocation failure cannot partially replace the tag/interface. ESS endpoint/path failure propagates, unwinds acquired endpoint ref/state, and avoids publishing the failed usecase endpoint. The existing service remains source-built; no new UI, daemon or raw sysfs access was added.

The original adapter included verbatim in a host harness reproduces requested=1, selected=0, refs=2. A second harness compiles the actual patched CAF prepare/release/end and enable_snd_device/disable_snd_device functions, with modeled CAF shared-backend call order. It passes overlapping refs, nested temporary zero, same path reset/reapply, last close, mixer failure, backend allocation failure, retry, preference change rejection while active, and speaker-first bypass.

Limits: the full Android check_usecases_codec_backend/select_devices path was not executed. The exclusive initial profile rejects a new conflicting physical output while another ESS stream is active instead of silently switching it; complete notification/combo transitions, ignored errors at legacy callers, and restoration of a previously playing stream after a multi-usecase partial failure remain to be tested and improved. Host tests are not whole-Android lifecycle tests. Mixer reset success/readback and physical mute/gain were not verified.

## R1-A03 — Normal only

20a stock normal route has HEADSET TYPE=1, and distinct Advanced/AUX routes have different type/gain settings. The 20j S2 runtime evidence shows 44.1/16 source mixed to 48 kHz PCM16, not native 44.1. A private candidate composes the stock normal type/gain path with the stock headphones endpoint path and preserves the exact SEC_MI2S deep-buffer and low-latency usecase routes. No V20 gain or ACDB substitution. The pinned V20 complete path provides ordering context, not proof of Q8 electrical safety. The kernel Bypass setter interprets 1 as HiFi-to-bypass when applicable, 0 as conditional bypass-to-HiFi; the full DAI/amp startup ordering has not been verified. Thus the candidate is not an approved complete route.

The private policy candidate removes direct_pcm and wired compressed_offload. No automatic impedance classification, Advanced, AUX, native 44.1, DoP or filter UI. No hardware claims. The tracked fallback header compiles with ANNA_DAC_CONFIG_REVIEWED=0; ESS selection and service readiness stay disabled without a separately reviewed override. Do not create such an override merely to pass a build.

## R1-V01 — source and firmware provenance

- [w4-input-provenance.json](w4-input-provenance.json) has 17 actual input records: stock X800L20a hashes, pinned MSM8996-common source candidates and exact tracked modern C policy source. X800L20j is explicitly the runtime baseline, not the raw file source. No 20j file hash invented. Stock 20a audio_effects.xml/audio_tuning_mixer.txt are absent at vendor/etc; listen_platform_info.xml is at system/etc. Modern replacements come from the pinned common checkout, not falsely labeled stock.
- [w4-source-lock.json](w4-source-lock.json) records exact base/final/tree hashes and per-patch SHA256. CAF final `96a6c8c28a4f084db33e244ecae9bff58d19f7f7`; LGE final `2cb5253fcacf1eb03c5becf6478dccff63f57965`. Eight ordinary Git commits, deterministic replay in independent clean clones reproduced both downstream commit and tree IDs. The old port.py is historical migration/anchor reference, not the W4 source installation path.
- Private staging was executed against the actual local extracted 20a tree and exact upstream; 14 staged candidate files verified by SHA256, including all seven Q8 ACDBs. Private location relative to W4 workspace: `private-candidate/`. No original or generated proprietary XML, calibration, firmware or raw device logs committed. The candidate is not a validated A15 vendor closure.

## W1 / W5 handoff

W1 remote inspected at `c4693c935fce712c9dc2eff3d4bcad27d3616847`; its local manifest maps CAF to `hardware/qcom-caf/msm8996/audio`, LGE to `hardware/lge`. No complete Android .repo checkout was found under the inspected local WSL home; W1 reports kernel work, not an Android HAL build. **No actual m/Soong module compilation occurred.** Do not report BUILD_VERIFIED for Android targets.

After W1 supplies a real Android checkout at its upstream manifest pins, replay W4 commits in the dedicated clean projects, before exporting the final resolved source lock:

    python3 tools/audio/apply_w4_sources.py --caf "$ANDROID/hardware/qcom-caf/msm8996/audio" --lge "$ANDROID/hardware/lge"
    python3 tests/audio/test_w4_caf_backend.py --caf "$ANDROID/hardware/qcom-caf/msm8996/audio"
    python3 tests/audio/test_w4_caf_route.py --caf "$ANDROID/hardware/qcom-caf/msm8996/audio"

W5 should wire the real source-built modules (not stock primary HAL):
`audio.primary.msm8996`, `audio_amplifier.lge`, `vendor.lge.hardware.audio.dac.control@2.0-service`, `android.hardware.audio.service.lge_msm8996` and the existing primary 6.0 HIDL interface/effect dependencies from device/lge/anna/audio/product.mk. Compile the first three with actual W1 lunch/Soong, and then validate service registration/SEPolicy/VINTF. Amplifier and HAL must use the same W4 CAF header. Keep `AUDIO_FEATURE_ENABLED_EXT_AMPLIFIER`, `BOARD_LGE_HAS_HIFI_QUAD_DAC`, and the existing LGE vendor policy, but do not require the old D dac_plugin.h for source compilation: W4 LGE no longer includes it. No new daemon/UI.

The existing board.mk/product.mk reviewed inputs/approval gate is **not** yet replaced by W4 (W1/W5 owned integration). Separate development compile from release/install approval; no fabricated review booleans. Use candidate private configs only after W5 reviews CAF path/PCM/ACDB compatibility; place seven exact Q8 ACDBs at `vendor/lge/anna/proprietary/vendor/etc/acdbdata/` privately. Source-pinned replacement effects/tuning/output/listen configs are candidates; the raw stock platform/mixer and derived normal policy require actual product review. The private manifest records the output hashes and each source hash. Do not copy stock audio.primary binaries. The actual DSP/ACDB loader and proprietary dependency closure, init and namespace compatibility are unresolved.

To reproduce private candidate staging (new output path outside source worktrees):

    python3 tools/audio/stage_w4_inputs.py --stock20a <S4-system-tree> --common <pinned-msm8996-common> --out <new-private-output>

## W4-R2 — actual shared-backend dispatcher and W1 source-only contract

This follow-up supersedes the narrower endpoint-only test limits above.

- CAF patch 0005 freezes the prepared backend mapping across a nested routing transaction, including a speaker-first bypass choice. Conflicting outputs are rejected rather than silently moving another active ESS stream to an unreviewed endpoint; split-device enable failures unwind acquired children.
- The ESS branch in the actual CAF `check_usecases_codec_backend()` now takes a cached BE snapshot, reconfigures the existing headphone usecases, and on failure detaches partially rebuilt routes, rewrites both saved rate/format controls (ignoring client override only for rollback), and reattaches the previous routes. If reset or rollback itself fails, clear software route ownership, latch a fault, and refuse wired route enable until HAL restart. This is logical failure containment, not physical mute/power confirmation.
- `select_devices()` has a same-endpoint current-stream recovery attempt only when the prior cached BE still matches. The main routing-parameter caller returns a rejection and restores its requested device bookkeeping; lost streams are marked on the stream object with atomic acquire/release so the PCM write hot path does not acquire a new audio-device mutex. Its next write invokes existing standby recovery and returns an error. Full Android execution of select_devices/out_set_parameters/out_write and other legacy callers is not yet tested.
- Initial ESS selection/dispatcher is restricted to ordinary stereo 48 kHz PCM16 wired-headphone playback, not DIRECT or COMPRESS_OFFLOAD. High-rate setter tests remain independent mocked control traces, not permission to play high-rate ESS. Other entry points, client-enforced BE parameters, actual notification routing, and call/PM mode transitions still need integration review. No new service, UI, or hardware access.
- Actual source harness `test_w4_caf_shared.py` compiles the whole shared-backend dispatcher, derive function, endpoint/route apply-reset functions and new ESS transaction helpers. Android list/mixer/calibration/BE dependencies are stubs. It exercises two already-active streams and third-stream force routing, failure at the second usecase after a first is reattached, partial backend update failure, rollback failure, no-change path, rejection of unsupported initial streams, and route-lost state. The actual platform rollback/setter is tested separately with trace-only mixer controls. Earlier original adapter and index counterexamples still reproduced. See [W4-R2-HOST-TESTS.txt](W4-R2-HOST-TESTS.txt).
- W1 advanced from the older environment-based development lane to a distinct `lineage_anna_dev` product at `f2c6d865b345d6982b5588f3cb563cba929a9e72`. W4 adds only `config/audio-development.mk`, setting `ANNA_AUDIO_SOURCE_ONLY := true`. It leaves W1-owned source-board/source-product and the old release gate unchanged. CAF/LGE Android.mk pass the same macro, forcing the fallback header even when an override exists. Exact W1 BoardConfig/source-board/source-product were evaluated by GNU Make with the actual W4 config: all four source audio modules present, no private copy rules. C header syntax check with an intentionally failing override confirmed it is not included. Earlier overlapping local edits to board/product were discarded, not merged into W1.
- W1 actual audio build entrypoint at the above pin was invoked against its shared workspace only while prerequisites were missing. Result: exit 2, `BLOCKED: full Android source checkout/device missing`; build/envsetup.sh and Soong absent. No m invocation or Android artifact. The W1 source checkout was not modified.
- Final pinned CAF/LGE identities are in w4-source-lock.json. Fresh replay of all eight commits and original/fixed host regressions succeeded. The new W4 CI commands are in the existing inactive template, not an executed GitHub workflow.

Remaining P1 constraints: CAF still negotiates/writes BE before the original shared-backend teardown (upstream ordering). Physical mute/gain and safe clock/format transition ordering are unverified. Cached rollback is not physical readback. Full Android HAL/amplifier/service compilation, VINTF/SELinux and vendor dependency closure remain blocked. Normal candidate remains private and unapproved, and no high-rate/Advanced/AUX/impedance/DoP/native/filter work is enabled.

## CI publication

Local actual-source regression and patch replay passed. The GitHub OAuth credential rejected the workflow-file push (missing workflow scope). The workflow is retained as a non-executing template at tools/audio/ci/audio-w4-source.yml; W4-specific remote CI has not run. Activate it only with appropriate repository permission.

## Verification status

| Target | Status |
|---|---|
| R1-A01 original reproduction, actual patched getter/setter host tests | STATIC_VERIFIED; host executables built |
| R1-A02 old adapter reproduction, actual patched endpoint host tests | STATIC_VERIFIED; host executables built |
| Eight downstream commits replayed, hashes/tree IDs identical | STATIC_VERIFIED |
| File-level input provenance and 14 staged candidate file hashes | STATIC_VERIFIED |
| Actual shared-backend dispatcher and rollback host cases | STATIC_VERIFIED (mock Android dependencies) |
| Exact W1 source-only Make/header contract | STATIC_VERIFIED |
| Full Android select_devices/write path, physical backend ordering and product integration | IMPLEMENTED_UNTESTED / BLOCKED |
| Normal analog output / amp type / DSP repack | NOT_EXERCISED |
| Android HAL, amplifier, DAC service full compile/link | BLOCKED |
| Clock, gain, hotplug, suspend/resume, load-specific impedance, physical PCM | NOT_EXERCISED |
| Custom boot/install | BLOCKED by W0/approval |

No real device was connected or modified in W4. Do not integrate as an installable ROM. This report is a handoff for independent review and W1/W5 development build.
