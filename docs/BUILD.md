# Q8 development build — W1

Development compilation is not installation authorization. The following replaces the E/F approval-gated development instructions. F historical evidence remains in reports/integration/F-FINAL.md. See reports/integration/W1-BUILD.md for actual verification and outstanding blockers.

## Native Linux workspace
Use x86-64 Linux ext4, a separate checkout from the project, not /mnt/c or /mnt/d. On WSL verify Windows physical backing free space, VHD location, df, RAM, swap and disk media. 400 GB is the AOSP planning recommendation, not a hard development gate. Shallow sync in bounded batches, with a measured 50 GiB physical/Linux reserve and a 55 GiB stop threshold. Current C: WSL can be used until real space is insufficient. Source, out and caches need separate budgets. Full sync checks actual Windows backing volume for a WSL distro root (not just virtual df); non-root mounted VHDs need an independently established safe configuration. Do not move WSL or change settings without explicit permission. Use JOBS=6 for initial Android compile, JOBS=8 for kernel, measure peak usage; no ccache until measured. Existing WSL 31 GiB/8 GiB swap is sufficient for component work, not validated for Android.

User-space Git LFS is required; actual Ubuntu noble package git-lfs 3.4.1-1ubuntu0.4 was extracted with dpkg-deb into a private tool directory and put on PATH (no system install). Fresh repo init enables Git LFS; the final sync hydrates existing LFS checkouts and rejects pointers. User-space official repo launcher; verified implementation v2.74.1 / 83eb32ef8758d5f89bdc7237b7513e40cadd1409. Install actual Ubuntu build dependencies, Git, Python, make, bc, bison, flex, m4, dtc, and branch-specific AOSP prerequisites. No system changes implicit in scripts.

## 1. Source checkout

    bash tools/build/sync.sh init "$ANDROID"
    # Optional limited source sync for W4/W5; no full lock claimed:
    bash tools/build/sync.sh components "$ANDROID"
    # Resume only missing shallow projects, preserving a pristine base:
    SYNC_JOBS=4 bash tools/build/sync.sh sync "$ANDROID"
    # Optional bounded work window (exit 75 = incomplete, not a full lock):
    SYNC_SECONDS=120 SYNC_BATCH_LIMIT=2 bash tools/build/sync.sh sync "$ANDROID"
    # On a second fresh workspace, replay full resolved BASE lock:
    bash tools/build/sync.sh locked "$ANDROID2" "$ANDROID/.q8-base-resolved.xml"

Manifest root is exact LineageOS 22.2 commit 05181905a9103bc867995b7fe95cac624ce7ec11; manifests/local/anna.xml extends real CAF and toolchain projects and adds device/common, LGE, kernel, timekeep. The AOSP compiler repo is pinned to 96266255abde668f1bf100bf2c47363b96b7a21e (android-15.0.0_r32) with native repo v2.74.1 sparse-path for clang-r536225, clang-stable and soong. This is an explicit sparse development checkout, not a full materialization of every unused compiler version; the resolved lock preserves the sparse paths. Use partial clone blob:none on init to avoid unnecessary blob transfer, including resuming a failed prebuilt fetch. The root contains floating transitive refs; the base lock is exported only after actual full sync. The five-component sync is not that lock. Keep pristine base manifest immutable; never use a partial or downstream manifest as a fetch lock. Do not run repo sync over patched local checkouts; use a separate pristine workspace or reapply known commits after an explicitly planned sync. prepare-device.sh imports the tracked device/lge/anna subtree as a normal local Git project; it never overwrites an existing checkout. Run it after a partial init if needed. Record exact monorepo SHA, tree and derived commit. No proprietary files in the public project.

## 2. W2 kernel

    JOBS=8 bash tools/kernel/build_kernel.sh dap "$KERNEL" "$REPORT/kernel-dap" "$CLANG" "$GCC64" "$GCC32" objects
    JOBS=8 bash tools/kernel/build_kernel.sh diagnostic "$KERNEL" "$REPORT/kernel-diag" "$CLANG" "$GCC64" "$GCC32" dtbs
    JOBS=8 bash tools/kernel/build_kernel.sh dap "$KERNEL" "$REPORT/kernel-full" "$CLANG" "$GCC64" "$GCC32" vmlinux

Profiles: reference = V20 control; diagnostic = ANNA with ESS and SEC MI2S drivers disabled; dap = ANNA with ES9018/SEC MI2S enabled and actual codec/CPU/GPIO DT node structure checked. All use Clang 12.0.5 + GCC64/32 exact pins from SOURCE_LOCK. Each builds a clean deterministic downstream worktree from kernel/anna/series and emits inputs.txt, resolved.config, build.log and hashes. config target resolves Kconfig only. No electrical match or installation claim. Legacy reference-pinned.sh and kernel-standalone.sh delegate to the same recipe. W2 owns patches and hardware-candidate.config; integration must extend series to 0004–0006 and retain W1's single entrypoint, then re-test both profiles. W2's independent commit hash differs from W1 because the patch set/metadata differs. Do not equate the two.

For Android, fetch the actual local downstream kernel commit into the repo project and commit the same resolved.config as arch/arm64/configs/vendor/lge/anna_dap_defconfig (or diagnostic equivalent). The W1 dev BoardConfig defaults TARGET_KERNEL_CONFIG to that real file; W5 may override with an actual ANNA config, not a V20 defconfig. Record the new commit/tree and compare the effective Android Kbuild config to the offline resolved config. The dev BoardConfig selects the pinned Clang path; exact Android build flags/config/toolchain equivalence is NOT_EXERCISED until the full Android tree is available.

## 3. W4 audio

After integration of the exact W4 source revision (or run from its own clean checkout), replay the ordinary commits into the actual Android repo projects:

    python3 tools/audio/apply_w4_sources.py --caf "$ANDROID/hardware/qcom-caf/msm8996/audio" --lge "$ANDROID/hardware/lge"
    python3 tests/audio/test_w4_caf_backend.py --caf "$ANDROID/hardware/qcom-caf/msm8996/audio"
    python3 tests/audio/test_w4_caf_route.py --caf "$ANDROID/hardware/qcom-caf/msm8996/audio"

Pin both downstream commit/tree IDs via W4's w4-source-lock.json. Do not rerun the old port.py transformer. W4 fallback header disables runtime ESS preference until genuine reviewed route input is supplied. Do not fabricate config approval. W5 supplies actual private Q8 calibration and runtime inputs using W4 provenance and existing anna_vendor_audit.py; no stock primary HAL or V20 calibration.

## 4. W5 Android product and compile

The compile-only product lineage_anna_dev inherits the real ANNA product definition and source module list, without requiring the old D review.json or proprietary runtime copy files. It is distinct from release lineage_anna. W5 owns actual board-development.mk, product-development.mk and optional audio-development.mk, not approval markers. Source-specific dependencies, init, VINTF, SELinux, kernel generated headers, linker namespaces and vendor ABI closure remain necessary. Full droid requires actual board/product development inputs; W5 includes audio/product.mk only with real private files.

    bash tools/build/build.sh graph "$ANDROID" "$REPORT/graph"
    JOBS=6 bash tools/build/build.sh audio "$ANDROID" "$REPORT/audio"
    JOBS=6 bash tools/build/build.sh rom "$ANDROID" "$REPORT/droid"

Uses the underlying Lineage lunch implementation with actual synced aosp_target_release (22.2 observed bp1a) rather than roomservice auto-sync. graph is m nothing, not compilation. audio requests the real primary HAL, amplifier, DAC and primary HIDL service. rom is droid only, not bacon or otapackage. Actual source cleanliness, resolved manifest, downstream revisions and build results recorded locally. The build wrapper requires a real full base lock and uses the same physical disk monitor as sync, with out on the workspace volume and ccache disabled. Missing inputs or compiler failures must be fixed, never bypassed with dummy files. No private logs/images uploaded.

## 5. Release/install

The existing tools/build/gate.py and release-build.sh retain the approved immutable release contract, private hash checks and original lineage_anna product gates. Development never writes an APPROVED profile or uses release-build.sh. No development output may be flashed; only a separately reviewed exact boot/recovery, hardware safety, partition, vendor and release decision plus explicit user authorization can permit device operations. No device commands in W1. No trusted runner enabled by W1; local execution is preferred. Public CI runs static checks only.
