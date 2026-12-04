# W0 — Exact ANNA Boot Feasibility

- 조사일: 2026-12-05 (KST).
- 개발 기준: `d230a48c569d28e6715d0af0188471b55a0ba300` (PR #9 HEAD 직접 확인).
- 감사: [R1 PR #11](https://github.com/Superl3/Q8_Resurrection/pull/11), [감사 원문](https://github.com/Superl3/Q8_Resurrection/blob/def568d28ae9a4bd1f7451cab98d070db901d33f/reports/review/R1-INDEPENDENT-AUDIT.md), HEAD `def568d28ae9a4bd1f7451cab98d070db901d33f`. 원문 전체 조회 후 §4.1–4.3 별도 재독해.
- S4: PR #10 HEAD `d616da3c13a13869284ed7a3af180e4ad5aa28ac`; 개발 기준에 포함된 보고서 사용.
- Branch: `rework/w0-boot-feasibility`. 생성 직후 GitHub compare 결과 identical/ahead=0/behind=0, merge base = 지정 개발 기준.
- **판정: BLOCKED — X800L20j custom boot/recovery, 현재 조건에서 실행 가능한 후보 0개.**
- **R1-B01 P0: OPEN/BLOCKED. R1-B02 P2: 한정된 후보 조사 및 분류 완료(STATIC_VERIFIED 범위); exact binary/function/reachability 판정은 BLOCKED.** B02 연구 범위 완료를 취약성/언락 입증이나 B01 종료로 해석하지 않는다.
- **M 권고: HOLD_DEVICE_PORT — W0를 종료하고 X800L 설치 전제의 추가 DAP 기능 개발을 보류.** 영구적 불가능성이 증명된 것은 아니다. 이미 착수한 제한적 오프라인 통합 수정은 M이 별도로 판단한다.

## 1. 조사 범위와 증거 수준

실기 접근(ADB/fastboot/Download Mode/EDL 포함), exploit 실행/구현, 파티션 쓰기, 타 기종 loader 설치, 다운그레이드, 플래싱, 초기화, 보안 설정 변경을 하지 않았다. 독점 펌웨어/키/실기 원본 로그는 커밋하지 않는다. 이 문서는 설치 지침이 아니다.

GitHub에서 R1, BOOT_CHAIN, UNLOCK_FEASIBILITY, RECOVERY_PLAN, FIRMWARE_MATRIX, FIRMWARE_VERSION_DIFF, S4-HANDOFF, STOCK_FIRMWARE_OREO, 두 inventory를 지정 SHA로 읽었다. 로컬 PC에서는 %LOCALAPPDATA%/Q8-Resurrection과 firmware의 파일 목록, 두 extraction 디렉터리, boot-v2/boot-diff.json 내용을 읽었다. 동일 루트에서 X800L20j 및 X800K/L-01J 관련 이름의 아카이브를 재귀 검색했으나 해당 파일을 찾지 못했다. 다른 드라이브/WSL 전체까지 존재하지 않는다는 증명은 아니다. 로컬 MCP는 이후 LG 포털 HTTP 조회 시 두 차례 initialization conflict를 반환했다. W0에서 모든 KDZ나 partition을 다시 해시하지 않았다. 아래 해시는 S3/S4의 추출 검증 및 R1의 KDZ 재해시 기록을 근거로 한 것이며, W0의 새 해시 측정으로 표기하지 않는다.

증거 등급: exact device observation(보관 S1/R1) / exact build artifact(10h/20a만) / public model-specific documentation / adjacent model precedent / unverified claim. 각 후보를 EXECUTABLE(정적 전제 충족, 별도 승인 필요), REJECTED(명시한 주장 또는 조건 반증), INSUFFICIENT(증거/권한 미확보)로 구분한다. EXECUTABLE은 실제 부팅 성공이 아니다. 본 연구에서는 EXECUTABLE 없음. 공개 검색 부재는 역사적 불가능성의 증명이 아니다.

## 2. Exact X800L20j artifact acquisition

| 경로 | 관측 | 판정 |
|---|---|---|
| [LG-Firmwares #19809][F1] | 20j, 2.52 GiB, LGMX800L, LGT, 2019-06-20 catalog date, MD5 a9f1cd16444bf6851111603daf442c3b. 페이지에 reCAPTCHA/Download 버튼이 표시됨 | 가장 명확한 합법적 확보 후보. 실제 bytes/URL/다운로드 성공 미확인; 사용자 정상 다운로드 가능 여부 미확정 |
| [ROMDevelopers X800L][F2] | 이름 두 변형, 다른 빌드와 같은 2.98 GB 표기. 검색 색인에서 확인, 원 페이지 열기 실패 | 후보, integrity/availability 미확정 |
| [TimurGsm ROM13][F3] | 색인에 동일 이름 및 AFH/OneDrive 표기. 원 페이지 조회 실패, 직접 file id 미확보 | 후보, access/availability 미확정 |
| [azROM][F4] | X800K/L 여러 빌드 및 Google Drive 문구. 읽은 페이지에서 직접 링크 미확인 | 후보, 구매/접근 우회 없음 |
| [Firmware Drive][F5] | 조회 목록은 10h, 20a ZIP만 표시 | 현재 조회 결과 20j 확보 경로 아님 |
| 로컬 firmware 및 evidence | 10h, 20a 존재. 제한된 이름 검색에서 20j 없음 | 20j bytes BLOCKED |

카탈로그의 파일명/MD5는 제조사 인증서가 아니다. reCAPTCHA, 계정 제한, 결제를 우회하지 않았다. 직접 KDZ acquisition은 W0 미완료이며 다운로드 페이지가 존재한다는 사실을 가용성 입증으로 취급하지 않는다. 확보 경로는 남아 있지만 **현재 실행 가능한 custom boot 경로와는 별개**이다.

재개에 필요한 artifact: exact X800L20j_00_0426.kdz (원본, byte count, MD5/SHA256, internal model/software/target product, 출처). 신뢰할 만한 정식 경로에서 사용자 다운로드로 확보되면 기존 S3/S4 추출기만 재사용하고 별도 추가 연구 프레임워크는 만들지 않는다. package와 사용자 실기 partition의 byte equality는 별도 증거가 필요하다. 다른 모델 전체 덤프, 고유 보정/보안 partition, 의심스러운 도구 실행을 확보 조건으로 삼지 않는다.

## 3. 10h / 20a / 20j — actual differences

| 항목 | 10h | 20a | 20j |
|---|---|---|---|
| KDZ | 2,959,232,147 bytes, MD5 c926dececa7b507a979eedaac084c7a5 | 2,676,428,393 bytes, MD5 aec1349bc737ecaf46714c1986e62275 | 2.52 GiB catalog only, exact size/hash not measured |
| KDZ SHA-256 | d395e95028df9dd01216e7b64544a6b86fd7edb0d38e4a6a2204801911e0a4b1 | ccbc51bd8a3db3b7b2b0df2f0dc212255417e976b09c1c29cdaba80c3075314d | UNKNOWN |
| OS/kernel | 7.0 / 3.18.31-perf-g6a8f023-00012-g0a26d59 | 8.0 / 3.18.71-perf+ (2018-08-28) | stock 8.0 / 3.18.71-perf+ (2019-04-26) |
| Payload verification | 103/103 | 106/106 | NOT_EXERCISED |
| GPT | 7 LUNs, 68 entries | same 68 names/start/end/capacity | S1 68 names/capacities match; offsets unknown |
| Auth/rollback | OEM trust and hardware rollback unknown | DZ signed_security=Y, anti_rollback_ver=0; OEM trust/fuses unknown | S1 locked=1, green, enforcing; OEM trust and fuses unknown |

Actual extracted image hashes (full extractor output, not asserted flashable; references [I10][I10], [I20][I20]). Local directory lists contain these images, boot-diff.json confirms 48 changed / 3 same; the referenced S4 report additionally distinguishes decoded extents from padding. XBL/LAF/aboot etc are not inferred from kernel versions.

| Partition | 10h SHA-256 | 20a SHA-256 |
|---|---|---|
| aboot | 3361dabbf0a3d86ec3cff2392f9a1164d91c9c6385984321ed591eadc9f7ae8f | fbca0caaaa24a5b81281cfae1186f6cb0cd33148c7195f0fbc9e63f6e8caabe6 |
| xbl / xbl2 (same per release) | 697a37c7612c0f2c89bc17ff7f202d5629c5741b7c24d74f2290ccd9318bf8f2 | 3b0063b3512b2f91b443a2303f2a2aee5a7fdf3dd74d21e288d4997da2fbdaf1 |
| laf | 1d010a82ac5721adcd9566eda10ea401ee220c64572cd4ad00fd9a0bdf554618 | 15eae24bd6a33654fcb56e889688545dd791b6efb7ca1448bb7718943f718c43 |
| boot | 042856f918f4460fae535ab482ad5e9826e8b658ad59be252e8172ac792f3379 | 96e3cd1c8dcb62bddcc9ef620d74a0252b0b060d2fe4d20424a4af8a93a3e65a |
| recovery | fe2a227f98d5e7d4b6317f988f127d6abcd2323d0aae14dd51fb2e77f54d2538 | c5bdfeb2b51b327532bed8a5e84b52864498efe3673192d758f18eba2d169d09 |
| raw_resources | 7c8cb8ef0fe1ad5eacdb0e56bd90449f2dd65d431baaaea260d54eba34a5bcd0 | a2da9a1fd43573503714dd1dc7355815118e64d20e9a98a1dbd234107b2c9659 |
| tz | 5c88a370100817564ab7be822588afbe8dfd869ef86a4b2c82b6298087e94d7e | 2c554851a4eedb9dc6876ffaaec21a626fb0cb53e4f611844045570b5a05826f |
| rpm | 7db3dc8236eedc592fb020072315bf68119c317cbfc1ec39471181b4870f5ba1 | 299c9f5ce0392e6bd19386ce3bf67cfffbb727d35de2bcf2041ca76cae4ba5be |
| devcfg | 9be33cadaa3eaa09eeb8ed58d2d15077c88d2c6d0b9e59f9d74aa97415bb6008 | 9a04cf5a81651b3434b1ecfc1e67bc11ca56603eb9c2c5c4070542b7d71ec402 |
| hyp | 8ea8f1b29cb75e5f40925fbdb8184a45eaa41824a1f2d5c29261dfab4d608a56 | eb658b9b9b02cb0f666d43c23d07d9d308949ac224675af1f6fcfafa6109d574 |
| pmic | 1c8e08dd1efdd8e37b9a028db5a75c89ee7d82263712b472b943efb45fd02c26 | fac3455b039df6d7955522aba30e432df127c599122d860a740d166bb0fa1468 |

Every 20j partition SHA above is UNKNOWN. 10h/20a equality is disproven for those partitions; 20a/20j equality is neither proven nor disproven at the byte level. 20a and 20j share a kernel version label, not a demonstrated identical kernel or loader. Padded 0.laf.img is 100,663,296 bytes vs GPT 50,331,648; six oversized outputs are not installation images. R1 notes embedded BootSignature verification does not establish OEM trust. No model-specific boot acceptance branch or signature certificate chain verified for exact 20j; no new binary reverse engineering claimed.

## 4. Model boundaries and original GPL source

| Model | Evidence and purpose | Signature / rollback / access / rescue |
|---|---|---|
| LGM-X800L (anna_lgu_kr) 20j | Target S1 locked/green/enforcing; exact catalog | Actual OEM trust, fuse values, debug entitlement, independent recovery unknown |
| LGM-X800L 10h/20a | Exact stock KDZ verified statically; major boot chain delta | Embedded signing/rollback metadata is not hardware state; no tested unlock/restore |
| LGM-X800K (KT) | [F4] lists 10h/20a/20j; Korean same family but independent build | bytes, signing domain, rollback, access, recovery unknown; not a drop-in loader |
| H970 (European Q8 2017) | [H1] identifies 2017 Q8 H970, Android 7/820; no exact boot artifact or supported unlock found | all four unknown; H970 is not H990 V20 nor H870 G6 |
| L-01J (docomo V20 PRO) | [J1] official MSM8996, 5.2-inch QHD, 7.0→8.0; [J2] support ended. Historical public Oreo source report below | exact source/archive/loader absent; carrier SIM unlock in specifications is not boot unlock; all four boot conditions unknown |
| V20 H910/H918/H990/US996D etc | [T1] lists selected V20 recoveries; [V1] US996D explicitly DirtySanta | model-specific precedent only; Q8 key/fuse/loader identity and recovery not established |
| G6 H870D/H873 | [G1][G2] ENG BL official Lineage variants | Engineering loader authorization is model-specific; no authenticated ANNA ENG loader/entitlement |
| Q8 2018 Q815/Q710 family | same marketing name, not 2017 ANNA | excluded as identity mismatch, no inference |

Original LG GPL: [HISTORY] records L-01J Oreo release of source in late June 2018 and LGM-X800K/L Oreo source in late July 2018, linking legacy LG searches for L01J and LGMX800. Secondary historical evidence, not original archive or verified SHA. The current [LG Mobile FOSS portal][GPL1] exists; legacy L01J search and bounded product-list-data queries (X800, L01J, H990 control) were inaccessible via web. Local HTTP inquiry attempt could not execute after MCP conflict; no positive/negative official search response. Targeted Korean/Japanese/English indexed queries did not yield a verified original archive; no current official model result, file name, release id, checksum, or successful download. Do not infer deletion or claim GPL original permanently unavailable.

- Historical ANNA code exists: [shminer pinned source][K1] 3.18.109 and [DevG6 pinned source][K2], R1 §4.3 notes missing connectivity include in the latter. Both are useful reference, **not** authenticated LG X800K/L or L-01J Oreo release matching 20a/20j.
- Acquisition lead: [LG official FOSS inquiry][GPL2] / opensource@lge.com. A narrowly scoped request for original X800K/L Oreo (20a/20j where available) and L-01J Oreo kernel/GPL tarballs, release identifiers, corresponding model/build/defconfig and licensing notices may resolve provenance. No email/form sent; no assumed entitlement or response time.
- Original Linux GPL source could improve kernel/board support and stock build comparison; it does not itself provide OEM private signing keys, an unlocked device or an authorized rescue loader. Treat this as valuable BSP acquisition, **not** a reason to extend boot research indefinitely.

## 5. Candidate assessment — R1-B01 / B02

Rows evaluate the exact target; a rejected inference is not a universal proof that a different future method cannot exist. No operational exploit details or device actions are proposed.

| Candidate | Exact tested scope / observed fact | Missing prerequisites and blockers | Decision |
|---|---|---|---|
| Official new LG unlock token | Developer issuance ended 2021-12-31 KST [U1] | No X800L eligibility, previously issued device token, or official replacement service known | REJECTED for new token issuance; any preexisting valid device-specific entitlement INSUFFICIENT |
| V20 DirtySanta | US996D official support [V1]; old V20 model-specific history | Target root/appropriate firmware and compatible authenticated loader/recovery, exact 20j boot acceptance and rollback unknown | INSUFFICIENT for Q8; direct equivalence REJECTED |
| 10h as a possible older software baseline | actual aboot/XBL/LAF different from 20a | 20j binary, hardware rollback state, authorized stock recovery, actual affected model/build; downgrade prohibited | INSUFFICIENT; treating package ARB or identical GPT as safe downgrade REJECTED |
| CVE-2020-12753 | [CVE1] bootloader vulnerability advisory broad OS scope; public researcher [CVE2] documents tested Stylo 4 Q710ULM 20a/20c SBL1 variant. ANNA 20a has raw_resources and XBL/aboot, hashes above; 20j exact bytes absent | Affected exact ANNA function and reachability, authorized prerequisite access, signature/rollback state and recovery unverified. Same release-label string or partition name is not applicability. No exploit/payload inspected or executed by W0 | INSUFFICIENT; public PoC direct applicability REJECTED |
| G6 ENG BL (R1 additional) | H870D/H873 official wiki [G1][G2], R1 original 2025 guide inaccessible | No ANNA-specific authorized engineering bootloader, signer/board/SoC/rollback matching, no recovery; no cross-model installation | INSUFFICIENT for a native ANNA equivalent; direct transplant REJECTED |
| Commercial Octoplus/Octopus (R1 additional) | [O1] v2.8.4 lists X800K/L/S direct unlock(test) and Read Full Flash; context is service/network/security functions. Prior A report of 20j LAF recognition, model mismatch and server authorization failure [O2]; original log inaccessible in W0 | Meaning of direct unlock is not verified boot unlock. Need independently documented X800L20j boot authorization and authorized supported read/restore with exact model profile; no purchase/invocation | INSUFFICIENT as read/restore lead; interpreting ad as custom bootloader unlock REJECTED |
| lglaf | [L1] Download Mode protocol tool, MIT license; no exact 20j support verified | Host/device access and authentication, actual allowed operations, and independent recovery unverified. Download-mode access is not unsigned boot authorization | INSUFFICIENT; no device operation |
| EDL/service recovery | [REC] no exact trusted programmer / no proven restore | Correct board, UFS configuration, authenticated vendor service, independent recovery and live support; no exact programmer evidence | INSUFFICIENT; EDL presence alone not executable |
| Stock OS root / generic root claim | S1 no demonstrated privilege escalation; related model claims not exact 20j | Authorized root availability, exact verified build, boot authorization still separate; root alone does not permit arbitrary boot | INSUFFICIENT; root implies unlock REJECTED |
| Stock recovery / LGUP with KDZ | 20a DZ includes LGUP_c.dll and .dylib metadata, 20j listing, no validated installed target profile | Verified exact package; tool/DLL compatibility and authorized restore scope, ability to recover if LAF/early loader inaccessible, unique-data preservation | INSUFFICIENT; stock package alone implies unbrick REJECTED |

Official TWRP LG list [T1] includes V20 and G6 models but no named ANNA/X800/H970/L-01J listing. Public Q8/H970/L-01J targeted search did not produce reproducible exact model custom boot proof. Related model support is not evidence of absence of every unofficial port. No Q8-specific signature verification routine, custom boot acceptance condition, trusted programmer or recovery test verified. R1-B02 has been dispositioned, not solved by unsupported inference.

## 6. Separate capability gates

| Capability | Exact 20j status | Acceptance condition for any separate authorized future phase |
|---|---|---|
| Stock Android root | BLOCKED | exact build documented privileged execution, without equating to unlock |
| Bootloader unlock | BLOCKED | actual documented authorization/lock state transition or otherwise approved custom-image authorization on exact model |
| Custom kernel/recovery execution | BLOCKED | actual independent custom image hash and distinct kernel identity, exact target provenance; no assumption based on a root shell |
| Stock recovery | BLOCKED | independently established exact-model restore compatibility and recovery coverage; preserve user/unique calibration data |
| Early-loader/LAF failure rescue | BLOCKED | independently available model-compatible authorized rescue, not reliant solely on the path that may fail |

The current scope cannot establish VERIFIED_ON_DEVICE for any of these capabilities. Previous stock observation does not equal port verification. Hardware rollback state and OEM signature trust remain unknown for every ANNA variant and unverified against target for all adjacent variants. Same geometry, same SoC, same catalog version, or same image size cannot establish them.

## 7. Termination / handoff to M

**No candidate is currently actionable for a device test. Do not open a new unbounded boot-research session.** Close W0 investigation with BLOCKED. This is a project decision input, not an instruction to give up or to alter existing branches. W0 makes no implementation change, claims no build/device success, and authorizes no testing.

Reopen only on material new evidence: (a) actual exact 20j original package / verified boot-chain bytes with model/build/sha and an objectively relevant candidate, (b) verifiable exact X800L/ANNA custom-image authorization or demonstrated authorized vendor service and independent recovery, or (c) original GPL package for a separately justified BSP comparison (not sufficient alone to reopen unlock). Before any possible test require M review, independently documented recovery and separate user approval. Do not keep repeating public keyword searches, create new audit tooling, rely on cross-model loaders, or develop more features on the assumption of installability.

M decision alternatives: 1) Hold device port until one-time normal KDZ acquisition or verifiable exact-model evidence; 2) keep existing shared 4.4/22.2 and ANNA hardware reference work as reusable static assets, no installable-ROM claim; 3) reconsider target (e.g. model with documented Android 15 boot/restore support and suitable DAC) or stop if no new evidence. W0 recommends 1 with bounded acquisition, otherwise 2/3. This does not invalidate R1's limited offline build rework recommendations, but makes additional Q8-specific feature investment contingent on M's explicit decision.

Validation: STATIC_VERIFIED for retrieved reports, local file presence, public documentary comparisons, recorded 10h/20a delta; BLOCKED for 20j acquisition, exact original GPL archive, candidate-specific binary authorization analysis, recovery/boot; NOT_EXERCISED for exploit/device/build/flash tests. No binary reproduction or new hash calculation claimed. No CI needed to establish boot feasibility; any report lint/bootstrap CI is not device verification.

## References (retrieved 2026-12-05; not operational instructions)

[I10]: https://github.com/Superl3/Q8_Resurrection/blob/d230a48c569d28e6715d0af0188471b55a0ba300/reports/firmware/X800L10h/inventory.json
[I20]: https://github.com/Superl3/Q8_Resurrection/blob/d230a48c569d28e6715d0af0188471b55a0ba300/reports/firmware/X800L20a/inventory.json
[REC]: https://github.com/Superl3/Q8_Resurrection/blob/d230a48c569d28e6715d0af0188471b55a0ba300/docs/RECOVERY_PLAN.md
[F1]: https://lg-firmwares.com/downloads-file/19809/X800L20j_00_0426
[F2]: https://romdevelopers.com/index.php?a=downloads&b=folder&id=23889
[F3]: https://www.timurgsmvip.com/lg-firmware-stock-download-rom13.html
[F4]: https://azrom.net/stock-rom-lg-q8-x800k-x800l-official-firmware/
[F5]: https://firmwaredrive.com/folders/44715
[H1]: https://www.phonearena.com/phones/LG-Q8_id10606
[J1]: https://www.docomo.ne.jp/support/product/l01j/spec.html
[J2]: https://www.docomo.ne.jp/support/product/l01j/index.html
[HISTORY]: https://seore.org/raw/LG%20Q8
[GPL1]: https://opensource.lge.com/product/list?ctgr=111&subCtgr=002
[GPL2]: https://opensource.lge.com/inquiry
[K1]: https://github.com/shminer/android_kernel_lge_g5/tree/88d0b6e4ed4b2540849da90c51eb776449bd2476
[K2]: https://github.com/DevG6/kernel_lge_msm8996_2019/tree/79d18034b87a8c73e6ae27a3e8a6b1014c9ca6bf
[U1]: https://9to5google.com/2021/12/06/lg-bootloader-unlock-program-closing/
[V1]: https://lineageos.github.io/lineage_wiki/devices/us996d/
[G1]: https://lineageos.github.io/lineage_wiki/devices/h870d/
[G2]: https://lineageos.github.io/lineage_wiki/devices/h873/
[T1]: https://twrp.me/Devices/LG/
[CVE1]: https://github.com/advisories/GHSA-f87g-8q5h-c2xf
[CVE2]: https://github.com/shinyquagsire23/CVE-2020-12753-PoC
[O1]: https://gsmserver.com/en/updates/octoplus-octopus-box-lg-software-v-2-8-4-is-out/
[O2]: https://forum.gsmhosting.com/vbb/f799/lgm-x800l-q8-support-request-solved-2382943/
[L1]: https://github.com/Lekensteyn/lglaf
