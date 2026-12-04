# Build infrastructure — E

Status: IMPLEMENTED_UNTESTED until CI evidence; actual builds BLOCKED. Base ec09080bb763c7b035afa41dc6fe319df8cca653; stock evidence 585965cb8f5688ef709c449137b2fd3da99b92e7; S runtime report head 3dfdb7a5dbb1c27e6f07d405bee7313768f89f2a. No physical device access.

## Build host
- Public standard GitHub Linux runner: 4 vCPU, 16 GB RAM, 14 GB SSD (published specification), 6 hour job limit. Use for fast checks, not full Android sync/build. Sources: https://docs.github.com/en/actions/reference/runners/github-hosted-runners and https://docs.github.com/en/actions/reference/limits .
- AOSP guidance: x86-64 Linux, at least 400 GB free disk and 64 GB RAM; https://source.android.com/docs/setup/start/requirements . Recommend 600 GB or more free SSD for source/out/cache, 64 GB+ RAM, persistent local Linux (or WSL2 Ubuntu on Linux ext4 filesystem, not /mnt/c). WSL2 is NOT_EXERCISED; check available memory, swap, free space and case sensitivity.
- Install git, repo, Python 3.11+, bash, make, dtc and branch-specific Ubuntu build dependencies per AOSP/Lineage instructions. Check repo version, java -version, make --version, df -h, free -h. Android prebuilt JDK/clang/gcc from approved manifest preferred; no assumed kernel compiler. GCC-only standalone script is a candidate until B approves toolchain/config/fragments.
- Use persistent out/ for incremental Soong/Ninja builds. Avoid whole-tree sync unless lock changes; retain checkout, verify lock again. No unverified USE_CCACHE flag: Android/Soong ccache integration needs measurement and branch-specific support. ccache can be evaluated for standalone kernel with matching compiler wrapper/config/toolchain; not enabled by default.
- Do not register persistent self-hosted runner on this public repo for untrusted PRs. Local Linux is default; separately configured managed large runner label q8-large-linux and protected environment q8-build-approved optional only for reviewed main/manual workflows. Q8_MANAGED_LARGE_ENABLED must remain false until M provisions runner, approval, Q8_WORKSPACE and Q8_VENDOR_MANIFEST. No automatic PR job targets that runner. Neither runner nor vendor provisioning exists yet.

## Approval and commands
M owns authoritative SOURCE_LOCK; E provides candidate inventory and proposal. M/F must supply flattened manifests/resolved.xml with explicit immutable SHA per project, and manifests/build-profile.json with status APPROVED, approval_ref, manifest_sha256, lunch (actual anna target), kernel_target (kernel or bootimage), rom_target (bacon or otapackage), audio_modules (approved module names), vendor_manifest_sha256. C must supply a private JSON mapping relative vendor/lge/ file paths to SHA256. Gate checks the approved manifest hash, per-project revision/cleanliness, and listed private files; C must independently confirm completeness. No approved profile or manifest included.

    python3 tools/test/validate.py
    python3 -m unittest discover -s tools/test -p 'test_*.py' -v
    python3 tools/build/gate.py
    bash tools/build/sync.sh /home/builder/q8-src
    # C provisions private inputs; do not publish
    bash tools/build/build.sh device /home/builder/q8-src /home/builder/q8-results/device /home/builder/private/vendor.json
    bash tools/build/build.sh kernel /home/builder/q8-src /home/builder/q8-results/kernel /home/builder/private/vendor.json
    bash tools/build/build.sh audio /home/builder/q8-src /home/builder/q8-results/audio /home/builder/private/vendor.json
    bash tools/build/build.sh rom /home/builder/q8-src /home/builder/q8-results/rom /home/builder/private/vendor.json

Device target runs m nothing (graph/configuration check, not compilation). Component builds run approved real m targets; results may be incremental. Standalone GCC kernel command: bash tools/build/kernel-standalone.sh SOURCE OUT EXPECTED_SHA DEFCONFIG CROSS_COMPILE CROSS_COMPILE_ARM32; B must supply exact values; no fragments/clang fallback invented. ROM target hashes newly produced ZIP files locally; no publish. Raw logs remain local; per-attempt report dirs must be unique. First diagnostic and SHA are heuristic; use signature + source/config SHA to avoid retrying unchanged deterministic failures. No automatic retries. Full root-cause or cross-PR conflict detection not yet automated; M compares branches and requests interface review on detected contract changes.

## Evidence / test interfaces
S baseline archive SHA is recorded in docs/STOCK_BASELINE.md (raw archive private). S2 runtime evidence is on S branch. S says manifest.json contains per-probe UTC, command, exit/access status and hash, raw_logs/<group>__<id>.txt. Exact raw schema and original collector not available in repo. Offline verifier accepts records/probes with path/log_path/file and sha256; unsupported format fails closed. Request S sanitized schema/fixture, not raw logs, before claiming compatibility.

    python3 tools/diagnostics/diagnose.py verify LOCAL.zip EXPECTED_SHA256
    python3 tools/diagnostics/diagnose.py audio LOCAL.txt
    python3 tools/diagnostics/diagnose.py privacy LOCAL.txt
    python3 tools/diagnostics/diagnose.py failure LOCAL-build.log
    python3 tools/diagnostics/diagnose.py compare stock-metrics.json custom-metrics.json

Comparison requires same model/workload/duration_s/screen_state/dac_state/input_rate_hz; optional metrics latency_ms, ram_used_kib, mean_power_mw, mean_temp_c. Audio parser conservative numeric/text summary, not physical PCM or DAC clock proof. Privacy scan heuristic; human review mandatory. No ADB commands or evidence uploads. Synthetic tests are not validation of S archives.

## M1 integration update
S3 is merged; use the published handoff, validation/reproduction helpers and local extracted inputs. S4 20a is now integrated as the main static firmware reference; X800L20j remains the runtime reference. S1 record path key is log; verifier updated and synthetic tests cover it. Actual Android build/profile remains BLOCKED. No fake resolved manifest or vendor approval. M1 development pins authorized for integration, not production. See SOURCE_LOCK and M1 wrap-up.


## F: actual offline component builds (independent review pending)

Use the exact toolchain commits in SOURCE_LOCK and `bash tools/build/reference-pinned.sh <kernel> <new-out> <clang> <gcc64> <gcc32>`. The pinned Clang/GCC layout matters: flattening GCC binaries into a wrapper directory makes vdso32 select the x86 host linker. The wrapper probes the actual ARM32 link; it does not modify system Python. Host dependencies must be present. The local reference build completed, including 22 DTBs and Image.gz-dtb; this is not an ANNA kernel.

The historical ANNA DTS candidate under kernel/anna/candidates is actual GPL source, not automatically enabled. Its isolated make dtbs/vmlinux controls do not approve an installable kernel. The normal anna build gate remains unchanged. Follow its README and F-FINAL.

For the source-built audio product, extract the S4 Q8 ACDB files privately:
    python3 tools/anna_vendor_audit.py extract --firmware X800L20a --kind calibration --kdz <20a-kdz> --root <S4-system-tree> --vendor-root vendor --build-prop build.prop --out <workspace>/vendor/lge/anna/proprietary --expected-kdz-sha256 ccbc51bd8a3db3b7b2b0df2f0dc212255417e976b09c1c29cdaba80c3075314d
    python3 tools/anna_vendor_audit.py verify --firmware X800L20a --kind calibration --out <workspace>/vendor/lge/anna/proprietary --expected-kdz-sha256 ccbc51bd8a3db3b7b2b0df2f0dc212255417e976b09c1c29cdaba80c3075314d

The output must be a new private directory outside Git worktrees; Android workspace root may contain separate repo projects. C's approved vendor hash manifest must include all seven exact Q8 ACDB inputs. Do not package the stock primary HAL or publish any ACDB. If vendor/lge/anna is an existing Git checkout, stage privately outside it and copy only reviewed files to a non-tracked/ignored workspace per C. No full Android sync before a flattened approved manifest and sufficient backing disk. See F-FINAL.
