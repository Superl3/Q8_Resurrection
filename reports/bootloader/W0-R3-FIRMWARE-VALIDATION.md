# W0-R3 — Firmware mirror validation, service evidence, stock kernel config

Date: 2026-12-05 KST. Parent W0-R2: 1de8f87cf5bbdeea387a22ba22daf75562513d4f; PR #12 open/unmerged at start. Research only, no physical device access or changes.

## 1. New firmware mirror evidence

- ROMDevelopers has a separately named 2022-08-14 listing `LGMX800L_LGT_X800L20j_00_0426.kdz`, displayed 2.52 GB, closer to LG-Firmwares catalog than the older generic 2.98 GB listings. Public search index confirmed. Direct local PC HTTP HEAD returned 403; no authentication/access bypass.
- TimurGSM 2021-10-04 article, section 62, has three hyperlinks on X800L20j. The Google Drive file ID is `1E4Vvb1YZsjFDKIB4HcMlHBK--B2bMOSn` (original href contains a duplicated query/URL; normal file-view URL used). Local HEAD returned HTTP 404. Treat as unavailable in this session, not proof of deletion.
- The AFH ID `14943124697586359917` is reused for BOTH X800K20j and X800L20j in that article. Local HEAD HTTP 200, GET HTML title generic and body contains `<h1>404 not found</h1>`. No valid file metadata. REJECT as a validated exact-model artifact; HTTP 200 alone is not file availability.
- SharePoint link in same article was inaccessible via web; file access not established. Do not infer that these are independent working copies.
- LG-Firmwares exact catalog remains known: X800L20j_00_0426, 2.52 GiB, MD5 a9f1cd16444bf6851111603daf442c3b. No bytes/hash/metadata newly validated; no downloads or payments.
- AndroidFileHost folder 337613 lists only 10h/20a archive entries, not 20j. Both 10h and 20a are already in local firmware directory.
- On 2025-04-14 LG officially announced shutdown of FOTA, Update Center, LG Bridge, including service-center software upgrades, effective 2025-06-30 00:00 KST. Thus current LG Bridge online recovery/download cannot be treated as an available fallback. This does not prove local offline service tooling or every archive is unavailable.

## 2. Exact X800L service evidence (newly accessible original)

GSMHosting original thread now accessible (previous W0/R2 relied in part on prior records/search snippets). April 2018 third-party report: X800L V10h, Android 7.0, LAF 1.1, Octopus LG 2.8.3, reported successful FRP service operation. This is evidence for a specific historical maintenance operation on a different handset, NOT Android root, bootloader unlock, arbitrary boot-image write/authorization or full stock restore. Do not reproduce the operation, switch to an unrelated model profile, or publish the identifiers/logs.

May 2020 reports for X800L V20j Android 8.0, LAF 1.1, Octopus 3.0.2: Download/Emergency recognition and partition reading claimed, repeated incompatible model ID and server authorization failure. Neither full boot extraction nor recovery nor root proved. Earlier success on V10h cannot be extended to V20j.

Octoplus official current supported models list includes X800K/L/S. GsmServer v2.8.4 announcement lists Read Full Flash and test Direct Unlock, but no exact X800L custom bootloader unlock proof. Official product page expressly notes not all service features apply to every hardware/software variant. Octopus download page offers LG installer v3.2.4 dated 2023-11-16 and lists a software-accessible firmware support area. A legitimate vendor inquiry for exact stock KDZ and model-specific recovery/read-only availability is justified, but no purchase, contact, installation or service invocation performed. Root/boot/recovery remain separate.

## 3. Fresh local STATIC_VERIFIED result: stock 10h configuration

Local MCP recovered. Read only host file:
`firmware/X800L10h-s3/boot-analysis/4.boot-sections/kernel-config.txt` (132270 bytes). SHA256 recomputed using .NET SHA256 after Get-FileHash unavailable:
`d450673b251d29ce3a6fdb91b822e6a227061c4d5ee93d766cb928168f7bb051`
Matches S3 recorded config SHA. Exactly 4066 CONFIG or disabled CONFIG records counted. New measurement, not copied from report.

| Config | Exact 10h observation |
|---|---|
| CONFIG_MACH_MSM8996_ANNA / ANNA_KR / ANNA_LGU_KR | y |
| CONFIG_ANDROID_BINDER_IPC | y |
| CONFIG_MODULES / MODULE_UNLOAD | y |
| CONFIG_MODULE_SIG / MODULE_SIG_FORCE / MODULE_SIG_ALL | y |
| CONFIG_MODULE_SIG_SHA512 / SYSTEM_TRUSTED_KEYRING | y |
| CONFIG_DM_VERITY / DM_VERITY_FEC | y |
| CONFIG_SECURITY_SELINUX | y |
| CONFIG_IKCONFIG | y |
| CONFIG_IKCONFIG_PROC | not set |
| KEXEC / CRASH_DUMP | zero matching config records; do not infer absence of every implementation from missing option |

Linux kernel documentation confirms normal enforced module signing accepts valid signatures trusted by the kernel. Thus stock root alone does not imply acceptance of arbitrary unsigned driver modules; do not treat stock modules as an alternate unmodified custom-kernel path. The configuration does not prove all runtime security behavior. Binder presence is not proof of CVE-2019-2215. No exact security patch analysis performed, no exploit tests. 20a/20j config remains unresolved.

## 4. GPL and model comparison

LG official FOSS inquiry page active; accepts source/license inquiries, separate from technical support. No exact original X800K/L or L01J archive obtained. Secondary history documents Oreo source release in 2018, not proof of present download. Docomo official L-01J support page confirms end of repair and software update service. 2019-08-07 Japanese reporting identifies L01J20f July 2019 security patch; different from X800L20j May 2019. Do not equate model/build or adopt adjacent firmware. Historical kernel sources remain reference only.

## 5. Decision and next gate

CONTINUE_BOUNDED_ROOT_RESEARCH remains recommendation; R1-B01 remains BLOCKED. No new exact-model root or custom boot success, no device test. R3 has resolved ambiguity in several mirror links and independently confirmed a complete stock configuration and important limitations. Avoid repeating these same mirror/keyword checks. Prioritize exact KDZ via normal available sources or a legitimate support inquiry and exact OEM source acquisition for security-fix provenance. If no materially new evidence, keep BLOCKED rather than claim progress from repeated searches. No exploit execution, device access, downgrade, flash, proprietary payload publication or branch merge. User permission to consider root/downgrade is not approval for unspecified destructive tests.

## Sources

- https://romdevelopers.com/index.php?a=downloads&b=tags&tag=LG+MX800L+KDZ
- https://www.timurgsmvip.com/lg-firmware-stock-download-rom13.html (section 62)
- https://drive.google.com/file/d/1E4Vvb1YZsjFDKIB4HcMlHBK--B2bMOSn/view
- https://www.androidfilehost.com/?fid=14943124697586359917 (generic page 404; duplicated model link)
- https://androidfilehost.com/?flid=337613&w=files
- https://lg-firmwares.com/downloads-file/19809/X800L20j_00_0426
- https://solutions.lg.com/us/support/announcements-detail/notice-on-termination-of-services-of-lg-electronics-mobile-phone-software-upgrade-update-center-and-lg-bridge-USNTC20250410200140
- https://forum.gsmhosting.com/vbb/f799/lgm-x800l-q8-support-request-solved-2382943/ (2018-04-19 and 2020-05-19)
- https://octoplusbox.com/en/features/models/
- https://gsmserver.com/en/updates/octoplus-octopus-box-lg-software-v-2-8-4-is-out/
- https://octoplusbox.com/en/products/octoplus-lg-dongle/
- https://octopusbox.com/downloads/
- https://docs.kernel.org/admin-guide/module-signing.html
- https://source.android.com/docs/security/features/verifiedboot/
- https://opensource.lge.com/inquiry
- https://www.docomo.ne.jp/support/product/l01j/
- https://k-tai.watch.impress.co.jp/docs/news/1200598.html
- https://namu.moe/w/LG%20Q8 (secondary history)
