# W0-R2 — Root and stock downgrade research reopened

Date: 2026-12-05 KST. User explicitly permits considering root and stock downgrade as intermediate routes to LineageOS 22.2. This addendum preserves the original W0 report at d906cd33ab24df1373bed82027d325dfa4b9331c (PR #12, open and unmerged at start). No physical device actions, exploit execution, partition changes or actual downgrade authorized/exercised by this research task.

## Decision

CONTINUE_BOUNDED_ROOT_RESEARCH (recommendation to M); R1-B01/custom boot and independent recovery remain BLOCKED. The previous HOLD_DEVICE_PORT recommendation is narrowed: root/downgrade research is not exhausted; further Q8 feature work is still conditional on executable boot feasibility. This is not a declaration of successful unlock. No device-level pass.

## 1. New documentary evidence

- Google Project Zero original issue 1942 / 42451036 explicitly includes Oreo LG phones among potential affected devices based on source review; not a test of every LG model. CVE-2019-2215 is a local privilege escalation in Android Binder. Disclosure 2019-10-03, official Android patch level 2019-10-06. Canadian Cyber Centre AV19-223 (2019-10-07) independently repeats the LG Oreo affected family. This makes a bounded exact-stock kernel patch assessment justified; it is not proof of ANNA vulnerability or root.
- Exact stock 20j patch 2019-05-01 confirmed from pinned docs/STOCK_BASELINE.md (previous S1 observation); 20a patch 2018-08-01 per S4 inventory. Both precede mandatory October bulletin; earlier OEM backports remain possible. Dates, kernel version, and public family advisory do not determine exact vulnerability state.
- Official AOSP November 2016 bulletin assigns Dirty COW CVE-2016-5195 to supplemental 2016-11-06 level (includes 3.18). Reported Korean ANNA 10f security patch 2017-10-01 and 10h 2018-02-01 from secondary history. Thus older Android 7 alone is not a basis to expect DirtySanta compatibility. Exact ANNA patch state unverified.
- Official Lineage device metadata identifies V20 US996D DirtySanta variant; Lineage install documentation requires Android 7.0 base firmware for that model. This is a supported adjacent-device precedent, NOT evidence that ANNA downgrade/boot works, nor that Android 7 alone unlocks V20.
- Magisk official install documentation requires an unlocked bootloader. Root shell and verified-boot authorization remain separate. AOSP Verified Boot describes root of trust and rollback; does not establish ANNA-specific implementation or hardware fuse values.
- Repeated exact-model Korean, English, Japanese, Chinese searches did not establish a reproducible X800L/X800K/H970/L-01J root or custom boot success. A 2020 L-01J discussion explicitly expresses uncertainty about available rooting methods; anecdote only. LG Japan official L-01J product page confirms MSM8996/Android 7/QHD and DAC, not boot chain equivalence. 20j service thread shows emergency recognition/LAF 1.1 but model-ID mismatch. A forum thread labelled solved is not evidence of custom boot authorization. Searches returning Q815 2018/Q710 or SIM/FRP unlock are excluded.
- Additional indexed Chinese repair forum lists exact X800L20j file name, but actual bytes, original source and integrity unverified. No download/purchase. Existing catalog remains best concrete acquisition lead.

## 2. Downgrade evidence read from fixed baseline

| Build | Evidence | Rollback / availability |
|---|---|---|
| X800L20j | S1 stock patch 2019-05-01; catalog MD5 a9f1cd16444bf6851111603daf442c3b | Exact KDZ not acquired; runtime rollback unknown |
| X800L20f | X800L20f_00_1121.kdz catalog; MD5 7a6a7a1c3e725093400771fda26e1118 | Bytes not acquired; useful only if targeted comparison becomes necessary |
| X800L20a | S4 verified KDZ; patch 2018-08-01 | DZ anti_rollback_ver=0, signed_security=Y |
| X800L10h | S3 verified KDZ; stock 3.18.31 with 4066 IKCONFIG options | DZ anti_rollback_ver=0, signed_security=Y |
| X800L10f / earlier | 10f update history, no exact KDZ verified | Do not assume available or more suitable |

Both possessed packages share the reported zero rollback field. This is STATIC_VERIFIED for recorded metadata, not live hardware rollback acceptance. 48/51 extracted images changed between 10h and 20a, including critical loaders and LAF. Same GPT geometry does not establish restoration compatibility. No cross-model loader replacement, recovery deletion or arbitrary flashing is part of W0-R2. Downgrade has data loss/brick risk even with user willingness.

## 3. Bounded next gates

1. Exact 20j KDZ normal acquisition and hash/identity validation remains high-value, principally for restoration and exact-stock comparison. 20a and 10h can be used for offline BSP evidence while exact acquisition remains open. No need to collect every intermediate firmware without a question it answers.
2. Obtain exact OEM GPL release if available; compare published security-fix provenance with the specific builds, not generic version numbers or historical mirror. Use existing extracted configs and binaries for non-executing security patch verification and build provenance. Mark each result PATCH_PRESENT / PATCH_ABSENT / UNKNOWN only when supported; never equate patch absence to successful rooting. Original 20a/20j kernel source not yet available.
3. Root status is independent of custom boot. An acceptable exact-model, documented authorized root path would improve read-only device evidence; it would not close B01 or authorize loader writes. Actual custom kernel identity and independent stock recovery are separate acceptance criteria.
4. Before an actual stock rollback attempt, M must establish exact package, model-compatible authorized restore tooling, rollback eligibility and independent rescue coverage. User's willingness to consider downgrade is not blanket approval to execute unspecified destructive commands. Require a separate reviewed test plan and explicit approval.
5. Stop this reopened research phase when existing offline evidence is exhausted without material new exact-target evidence. Report BLOCKED rather than repeated searches, speculative success or irreversible trial-and-error.

## 4. Actual verification limits

- GitHub PR #12 head checked, original report preserved; pinned stock documents retrieved from d230a48c569d28e6715d0af0188471b55a0ba300. S4 boot-diff public old_hardware_config contains 368 selected hardware options, not a complete 4066-option config. No assumption about omitted options. The full stock config is local; 20a IKCONFIG not found.
- Local Desktop Commander SSE probe returned 429. Alternate local MCP returned initialization conflict. No fresh local binary read, full config inspection, hash calculation or patch verification. Exact 20a/10h/20j vulnerability status UNKNOWN.
- Documentary findings STATIC_VERIFIED; stock root, downgrade feasibility, custom boot, independent recovery BLOCKED; device/exploit/flash/build NOT_EXERCISED. No new exploit code, binaries, personal identifiers or raw logs committed.

## Sources

- Google Project Zero original issue: https://project-zero.issues.chromium.org/issues/42451036
- Project Zero publication, 2019-11-21: https://projectzero.google/2019/11/bad-binder-android-in-wild-exploit.html
- Android October 2019 bulletin: https://source.android.com/docs/security/bulletin/2019-10-01
- Canadian Cyber Centre AV19-223: https://www.cyber.gc.ca/en/alerts/android-security-advisory-5
- Android November 2016 bulletin: https://source.android.com/docs/security/bulletin/2016-11-01
- Lineage devices: https://lineageos.github.io/lineage_wiki/devices/
- Lineage install documentation preview: https://blob.lineageos.org/preview/wiki/506566/devices/us996/install/
- Verified Boot: https://source.android.com/docs/security/features/verifiedboot
- Magisk official documentation: https://topjohnwu.github.io/Magisk/install
- LG Japan L-01J: https://www.lg.com/jp/lg-mobile-phones/feature-phones/l-01j/
- L-01J discussion (2020, anecdote): https://www.reddit.com/r/lgv20/comments/ev45mq
- X800L service discussion: https://forum.gsmhosting.com/vbb/f799/lgm-x800l-q8-support-request-solved-2382943/
- Firmware index: https://lg-firmwares.com/lg-mx800l-firmwares/
- 20j: https://lg-firmwares.com/downloads-file/19809/X800L20j_00_0426
- 20f: https://lg-firmwares.com/downloads-file/17312/X800L20f_00_1121
- Secondary update history: https://seore.org/w/LG%20Q8
- Indexed additional catalog lead only: https://www.94shuaji.com/forum.php?99558=&mobile=no
- Pinned stock evidence: https://github.com/Superl3/Q8_Resurrection/tree/d230a48c569d28e6715d0af0188471b55a0ba300/docs (STOCK_BASELINE, STOCK_FIRMWARE, STOCK_FIRMWARE_OREO)
