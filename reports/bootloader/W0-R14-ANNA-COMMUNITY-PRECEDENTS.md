# W0-R14 — ANNA community debugging and modding precedents

2026-12-05 KST. Parent 0c1ce0a473f9ba32a6db5a06adba2acdff91a3c8. PR #12.

Scope: public historical work on LG Q8 2017 X800K/L/S and related H970, L-01J and LGV34, not Q8 2018/Q815. Searched English, Korean, Japanese and Vietnamese terms, including XDA, Reddit, GSM-Forum, GitHub-oriented search, stock conversion, custom ROM, root, download mode and USB hardware reports. Results are historical references, not project VERIFIED_ON_DEVICE. No personal identifiers beyond public author handles, raw phone logs, proprietary firmware, or bypass instructions are retained.

## Evidence register

| ID | Author/channel | Date | Exact target | Observation | Evidence limit |
|---|---|---|---|---|---|
| C01 | pintu_das, GSM-Forum | 2018-04-19 | X800L10h, Android 7 | Published service-tool log identifying firmware, LAF 1.1, and successful communication/partition-related service operation | Not custom boot, actual bootloader unlock, stock restore or authorization proof |
| C02 | azeem_butt2010, GSM-Forum | 2020-05-19 | X800L20j, Android 8 | Published log identifies MSM8996, LAF 1.1, Download Mode transition and initialization; later model mismatch and service authentication failure | Not repeatable repair procedure or successful unlock; no cross-model profile endorsed |
| C03 | Octoplus Box Team / Gsmserver | 2018-04-26 | X800K/L/S | Release 2.8.4 lists model support and full-flash reading capability | Vendor capability claim, not independent test or current service availability; advertised unlock is not bootloader unlock |
| C04 | Vo Minh / LGVinh | 2019-06-01 | L-01J, LGV34; X800 conversion target | Author claims stock ROM construction, conversion to Korean X800 for languages, and recovery from boot loops, missing download mode and 9008 | Commercial first-person claim, method, actual boot-chain authorization, binaries and source unavailable; video mentioned but not independently inspected |
| C05 | darkaeden, phamanhvu01 mentioned, r/lgv20 | 2020-01-28 | L-01J and related Q8 | DAP-oriented ROM/root discussion. Another commenter mentions EU-to-Korean Oreo conversion and an inactive XDA forum | No working root/custom boot demonstrated; original XDA conversion thread not recovered |
| C06 | tarusan22 public blog | 2022-05-02 | L-01J, LGV34 | Reports PC USB non-recognition, uses Wi-Fi file transfer, investigates battery drain and board fault, reports working display/back-cover swaps | Related variants only; update-induced USB issue is author's hypothesis, no cause established; no destructive repair method recommended |
| C07 | Mobile Solution VN / RootedLG | historical 2021 materials | L-01J, broad LG models including Q8 | Public service channel advertises LG repair/root activity | Specific ANNA bootloader unlock or custom kernel unsupported by retrieved evidence |
| C08 | Yuni Saragih | 2018-10-14 | LG Q8 unspecified | Claims LineageOS 15 beta with Note 8-derived port | UNVERIFIED/EXCLUDED: model, source, recovery provenance and boot proof missing; no linked binary should be installed |

References:
- C01/C02: https://forum.gsmhosting.com/vbb/f799/lgm-x800l-q8-support-request-solved-2382943/
- C03: https://forum.gsmhosting.com/vbb/13101655-post1.html
- C04: https://www.lgvinh.com/2019/06/unbrick-nap-tieng-viet-lg-v20-pro-l01j-v34.html
- Related author's V20 US996 work: https://www.lgvinh.com/2017/12/huong-dan-root-unlock-bootloader-twrp-recovery-lg-v20.html
- C05: https://www.reddit.com/r/lgv20/comments/ev45mq/
- C06: https://tarusan22.blog.fc2.com/blog-entry-14.html
- C07: https://t.me/s/RootedLG?after=685
- C08: https://dianariyanto.com/custom-rom-lg-q8-lineage-os-15-oreo/

## Implications and next work

C02 is strongest direct historical transport evidence for our exact 20j release. It does not prove current host/device communication or an accessible service tool. C04 and C05 are useful leads for stock conversion and recovery research, not authorization to cross-flash. C06 is especially relevant to R13 USB diagnosis, but L-01J and X800L are not assumed identical; intermittent connector, USB role/initialization, host and software issues remain possible.

Search priorities: recover original XDA Q8 conversion discussion and its artifacts from publicly accessible sources; establish exact Japanese and Korean stock boot-chain provenance; check public related-model kernel source archives; identify legitimate, exact-model rescue capabilities and normal USB reliability. No repeat Fastboot or Download Mode request, no commercial service inquiry or purchase, no flashing, no unverified executable download, no new kernel build or device change in R14. No reproducible ANNA-specific custom boot or root was found. Some original pages could be retrieved only through indexed excerpts; embedded video and old XDA links unavailable. Search not exhaustive and community silence is not proof that no method exists. R1-B01 and install authorization remain BLOCKED.
