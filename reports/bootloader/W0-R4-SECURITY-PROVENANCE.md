# W0-R4 — Stock security provenance and official support

Date: 2026-12-05 KST. Parent W0-R3: 2a76760a353eee4250b33ac99701134fc12b3440. PR #12, base integration/bringup (d230a48c569d28e6715d0af0188471b55a0ba300).

## Scope and decision

User reported the X800L20j download failed and asked to continue the remaining tasks. No further mirror/download attempts. This pass is a read-only stock security/provenance review and a legitimate OEM/support inquiry preparation. No device connection, exploit testing, security bypass, downgrade, flashing, purchase, external message submission, or main/integration merge.

R1-B01 remains BLOCKED. R1-B02 remains limited to previously documented candidate disposition; there is no newly validated custom boot/recovery path. Continue offline development/compile work independently of installation authorization. Do not infer boot eligibility from a stock patch date or a driver/module inventory.

## 1. New measurements from local host

STATIC_VERIFIED: fresh SHA-256 measurements of existing local files, rather than only quoting S4. Paths relative to the existing Q8-Resurrection workspace.

| Artifact | Bytes | SHA-256 |
|---|---:|---|
| firmware/X800L10h-s3/extracted/4.boot.img | 41943040 | 042856f918f4460fae535ab482ad5e9826e8b658ad59be252e8172ac792f3379 |
| firmware/X800L10h-s3/boot-analysis/4.boot-sections/kernel-config.txt | 132270 | d450673b251d29ce3a6fdb91b822e6a227061c4d5ee93d766cb928168f7bb051 |
| firmware/X800L20a-s4/extracted/4.boot.img | 41943040 | 96e3cd1c8dcb62bddcc9ef620d74a0252b0b060d2fe4d20424a4af8a93a3e65a |
| firmware/X800L20a-s4/comparison/boot-v2/boot-sections/4.boot/kernel-uncompressed.bin | 25478048 | 09bddf950eaaa593fc65604376aa6d28e4aa980e57f90d1a7a77aeef40e77596 |

20a uncompressed kernel hash matches S4. Embedded version 3.18.71-perf+; neither IKCFG_ST nor IKCFG_ED was found in the actual bytes (zero occurrences each). Existing 10h config hash matches S3/R3. A missing embedded config is not proof of disabled configuration options.

| Build | Evidence | Declared SPL |
|---|---|---|
| X800L10h | S3 inventory | 2018-02-01 |
| X800L20a | reread S4 property inventory, LGM-X800L / anna / Android 8.0.0 / SDK 26 / OPR1.170623.032 | 2018-08-01 |
| X800L20j | reread original local S1 capture, not fresh device access | 2019-05-01 |

20j S1 logs were reread and individually hashed:
- firmware__kernel.txt: 3.18.71-perf+, SHA-256 20013e180df081b3cccde4b666d916346676b519c891327d0dddc451745a8d7b
- firmware__kernel_build.txt: 2019-04-26 17:59:16 KST, SHA-256 01168949abc6e4fd7915d5b5bd65214b80d4ef7f5ae8872caeaa7fc44b47c666
- firmware__prop_ro.build.version.security_patch.txt: 2019-05-01, SHA-256 4e126a75e258a38aac98b7c47b67740fa2f2642aeb098e4502dfa6babd980c75
- firmware__prop_ro.lge.swversion.txt: X800L20j, SHA-256 ce5b697b85db35fe8cd6a6e3fa2b67e05357fb6979735c34d24ae8900c89f925

These are capture-file hashes, not 20j firmware hashes.

Reread existing S3/S4 file inventories: 23 stock module files in 10h, 18 in 20a; build.prop inventory SHA-256 respectively ee8663a896be5676a3ea8a228701031f698d8a829bf9d24818883764c9ddaa6a and 083ed822903151bdd581fb78585fd35ee4fabfc38bc7eaaaa69012cc917488cd. These last values are inventory observations, not freshly rehashed extracted files. A new module signature-trailer check did not run: local command validator rejected a multi-line invocation, subsequent local MCP requests returned uninitialized/429. No signature/authenticity or 20a signature enforcement result is claimed. Do not extrapolate R3's 10h module config to 20a.

## 2. Security patch provenance

Official Android August 2018 and May 2019 bulletins distinguish the first-day and fifth-day patch levels. A declared first-day SPL does not establish all fixes in the later tier for the same month, and an older SPL does not prove a specific fix is absent: OEMs can backport changes. A kernel release number, date, embedded config presence, and matching driver name likewise cannot establish source-level fix provenance. October 2019 bulletin is a separate reference for the Binder security issue discussed in R3; neither affected nor fixed status is established on these stock builds.

- Exact 20a OEM source and patch history: NOT OBTAINED. Existing LineageOS 4.4 source and related device sources are not exact LG 3.18.71 source.
- Exact 20j boot image and source: BLOCKED. User excluded repeated downloading.
- Per-CVE source-level inclusion status: BLOCKED / UNKNOWN, not a vulnerability verdict. No exploit-oriented analysis or tests performed.
- Stock security posture: historical declared SPL only; do not use old firmware as final daily-use OS. Retain Android 15 target and separate compile evidence from device security/installability.
- If LG supplies source: preserve archive/hash and license, establish exact model/build correspondence, validate ordinary security-fix provenance against vendor change history and public bulletins. A source archive without correspondence evidence remains a reference, not proof of the binary's contents.

## 3. LG official source and recovery support

LG's FOSS inquiry page was read directly, including the source/license category, model field, email and required privacy acknowledgment. It handles FOSS questions, not product installation or repair. The official mobile product-list URL and legacy LGMX800 search URL were inaccessible during this pass; this does not establish deletion of archives. No exact GPL archive located. Secondary historical claims of a 2018 release remain leads only.

LG Korea notices published 2025-04-14 and 2025-06-11 confirm mobile FOTA, Update Center, LG Bridge and software upgrades ceased 2025-06-30, including service-center software upgrades; the June notice also lists mobile after-sales consultation and repair. Therefore do not assume any supported online recovery service still exists. Ask about lawful archived material or an authorized offline recovery referral separately from the source request.

### LG FOSS inquiry — prepared, not sent

Official form: https://opensource.lge.com/inquiry
Category: Open Source License and Open Source Code used in our product; product category Mobile, model LGM-X800L.
Message (Korean):

안녕하세요. LG Q8 2017 (LGM-X800L, LG U+, 코드명 anna)의 오픈소스 소프트웨어에 관해 문의드립니다.

Android 8.0 순정 펌웨어 X800L20a_00_0828 (커널 3.18.71-perf+, 2018년 8월 28일 빌드, 보안 패치 수준 2018-08-01) 및 X800L20j_00_0426 (커널 3.18.71-perf+, 2019년 4월 26일 빌드, 보안 패치 수준 2019-05-01)에 대응하는 공개 대상 소스 코드와 라이선스 고지 자료를 요청드립니다.

가능하다면 해당 빌드에 대응하는 Linux 커널 소스, 기기별 defconfig, DTS/DTSI, 관련 빌드 스크립트와 빌드에 필요한 공개 대상 자료, 그리고 버전 구분이 가능한 아카이브 명칭 또는 공식 다운로드 위치를 안내 부탁드립니다. 기존 공개 아카이브가 폐쇄되었다면 제공 가능한 공식 대체 경로가 있는지도 확인 부탁드립니다. 다른 LG 모델의 소스보다 해당 모델 및 펌웨어 빌드에 대응하는 자료를 원합니다.

감사합니다.

## 4. Octoplus official support — prepared, not sent

The vendor's official contacts notice (2023-08-30) lists Telegram https://t.me/Octoplus_Support and Skype octopus.box.support. The support page is https://octoplusbox.com/en/help/contacts/. Email address was masked in retrieved text; do not guess it. Existing R3 historical model listing is not evidence of current working exact-model service. Obtain written confirmation before considering spending or device work.

Message (English):

Subject: Stock recovery support for LG Q8 LGM-X800L (LG U+, X800L20j)

Hello Octoplus Support,

I own an LG Q8 (2017), model LGM-X800L, LG U+ Korea, running Android 8.0 build X800L20j. LG has discontinued its mobile software update service.

Could you confirm whether there is currently an official, supported way to preserve and restore the original stock firmware for this exact model and build? Specifically, is stock recovery supported today, and can its availability and exact model/build compatibility be verified before any purchase or device operation? Does the official firmware support area still contain the original X800L20j_00_0426 package, and if so, can you provide its catalog identification and checksum or a legitimate acquisition route? Please distinguish offline stock recovery from features requiring an active remote server, and clarify any hardware or license requirements and whether user data would be affected.

I am asking only about legitimate stock firmware preservation and supported recovery, not security bypass, account removal, unlocking or use of another model's firmware.

Thank you.

## 5. Status and next gates

| Task | Result |
|---|---|
| 20a kernel and 10h config provenance | STATIC_VERIFIED |
| 20j captured SPL/build evidence | STATIC_VERIFIED (existing capture only) |
| Exact stock security fix inclusion | BLOCKED — corresponding OEM source/patch provenance unavailable |
| Additional module-signature inspection | BLOCKED — local MCP unavailable after initial reads |
| Official inquiry routes | STATIC_VERIFIED |
| Inquiry submission/reply | NOT_EXERCISED — user email/privacy consent or support channel needed |
| 20j firmware acquisition | BLOCKED — excluded from this pass |
| Custom boot/recovery | BLOCKED |
| Device actions | NOT_EXERCISED |

Continue W1/W2/W3 offline source/compile work without making new boot claims. Revisit W0 only with material new evidence (OEM source, authentic exact-model firmware or a documented authorized recovery route). No change to install authorization or the audit gate.

## References

- Android August 2018 bulletin: https://source.android.com/docs/security/bulletin/2018-08-01
- Android May 2019 bulletin: https://source.android.com/docs/security/bulletin/2019-05-01
- Android October 2019 bulletin: https://source.android.com/docs/security/bulletin/2019-10-01
- LG FOSS inquiry: https://opensource.lge.com/inquiry
- LG Korea upgrade shutdown: https://www.lge.co.kr/support/notice-NTC20250414473001
- LG Korea mobile service shutdown: https://www.lge.co.kr/support/notice-NTC20250609485001
- Octoplus official contacts: https://octoplusbox.com/en/news/official-octoplus-contacts/
- Octoplus support: https://octoplusbox.com/en/help/contacts/
- S4 evidence commit: d616da3c13a13869284ed7a3af180e4ad5aa28ac (PR #10).
