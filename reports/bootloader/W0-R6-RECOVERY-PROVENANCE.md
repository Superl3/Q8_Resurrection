# W0-R6 — Stock recovery provenance and LG-family cross-check

2026-12-05 KST. Parent 6271e2e4c76915a1d870b9e119c7fa14f8b12b54, PR #12, integration/bringup base d230a48c569d28e6715d0af0188471b55a0ba300.

User asked to continue all R5 research tracks. Exclude another 20j download attempt per earlier direction. This pass covers legitimate exact-model custom-boot authorization research, adjacent-family support, host recovery-tool provenance and current diagnostic build readiness. No device command, reboot, download-mode transition, EDL, exploit execution or implementation, flash, downgrade, installation, tool purchase, or cross-model substitution. No external messages sent.

## 1. New independently measured evidence: stock LGUP libraries

Local host recovered. Original X800L10h_00_0202.kdz and X800L20a_00_0828.kdz were streamed through SHA-256 again and matched S3/S4. The new read-only audit parsed actual V3 headers, checked record bounds, unique names and nonoverlap, and copied only the two named auxiliary members per package into a new private directory. Python exited 0. No executable was loaded or registered.

| KDZ | SHA-256 |
|---|---|
| 10h | d395e95028df9dd01216e7b64544a6b86fd7edb0d38e4a6a2204801911e0a4b1 |
| 20a | ccbc51bd8a3db3b7b2b0df2f0dc212255417e976b09c1c29cdaba80c3075314d |

| Build | Member | Bytes | SHA-256 |
|---|---|---:|---|
| 10h | LGUP_c.dll | 3077288 | 513df112fdf1f71714a44030cbc4e6e2413eca610abf0d92aa60e9aebf131281 |
| 10h | LGUP_c.dylib | 1224960 | 818b9930e742268e013261562bc0bbb0adda0df52b3dedceaf600cc47e73f949 |
| 20a | LGUP_c.dll | 3836368 | b41ca67d16f6c8a297d44ad544ea1d969662221ae7479f16f8302cf8e75b9924 |
| 20a | LGUP_c.dylib | 1368144 | 4c85e94aadad4996f792baa052647d0199063f401ab7abfcbfc25e3627ccf762 |

Both DLLs are PE32 x86 (machine 0x14c, optional magic 0x10b, 5 sections, DLL flag); PE certificate tables 7336/6096 bytes. Both dylib first magic bytes cffaedfe (Mach-O 64-bit little-endian marker only; signature not examined). FileVersionInfo reported LG Electronics and versions 1.0.31.0 (10h) and 1.0.36.0 (20a).

First Windows PowerShell Authenticode invocation failed because Security module autoload was unavailable. A new noninteractive PowerShell (pwsh) invocation successfully ran Get-AuthenticodeSignature and Get-FileHash. Both DLLs: status Valid, signer CN=LG Electronics Inc., OU=IT Team, O=LG Electronics Inc., L=Yeongdeungpo-gu, S=SEOUL, C=KR; timestamp certificate present. Both extracted DLL SHA-256 values rechecked equal to the table. Exit 0. This establishes Windows signature validation on those auxiliary files at the time of checking, not manufacturer authentication of the complete KDZ, current service compatibility, device boot signing trust, or permission to execute unknown code.

Local-only path: %LOCALAPPDATA%/Q8-Resurrection/w0-r6-recovery-audit/. audit_kdz_aux.py, verify_authenticode.ps1, aux-inventory.json, X800L10h/ and X800L20a/ hold the actual audit helper/output. No binaries, user paths or signatures/certificate payloads published. The helper was exercised on both actual KDZs; no synthetic regression suite claimed. Existing auxiliary files are not overwritten by the extraction helper.

Host probe: adb and fastboot commands available on PATH (not invoked). LGUP executable not on PATH or in three checked standard install directories (Program Files (x86)/LG Electronics/LGUP, Program Files/LG Electronics/LGUP, C:/LGUP). This is not an exhaustive host software inventory. No LGUP executable or USB driver was installed or invoked. Common DLL inclusion does not prove exact model support; host LGUP application version and recognition of X800L remain unverified. Different DLL versions/hashes are a real compatibility consideration, not a conclusion that one version is unsafe or interchangeable.

## 2. Exact and adjacent device support, new source check

Fresh official LineageOS/lineage_wiki main SHA 3446719771d0bfcd8356ca328b6b15882e414612. Listed 793 entries under _data/devices (directory response, not count of LG phones). No exact anna/h970/x800k/x800l/l01j/lgv34/v34 filename in this directory response. Official TeamWin LG list likewise does not name these exact models. Absence is not evidence of universal impossibility or every unofficial project. Targeted English/Korean/Japanese web queries did not identify independently reproducible exact-model custom boot evidence. GitHub repository-name search endpoint was rejected by connector, so no exhaustive repository-name search claimed. Direct wiki.lineageos.org pages inaccessible; official GitHub source and indexed documentation used instead.

| Family | Evidence checked | Disposition |
|---|---|---|
| G3, G4, V10 | Previous R5 historical Bump/UsU/official variants; TeamWin list reconfirmed | Historical architecture differences, not transferable proof. |
| G5 H830/H850 | Current Lineage directory includes both; H830 yaml lists 22.2/MSM8996 | Shared platform precedent, not ANNA authorization. |
| G6 H870/H870D/H873/H872 | Current source metadata and R5 pinned kernel fragments; H870D/H873 explicitly ENG BL and 22.2/MSM8996 Pro | Strong adjacent precedent. G600L engineering reference in R5 is not an authorized ANNA loader. |
| V20 US996D / F800L | US996D yaml explicitly DirtySanta, 22.2/MSM8996; F800L historical research remains as R5 | No newly confirmed exact F800L historical procedure or applicability. |
| Q8 X800K/L, H970 | Existing model-specific observations/catalogue; exact support absent in reviewed lists | No exact-model boot authorization established. |
| L-01J (docomo V20 PRO) | LG Japan and docomo confirm MSM8996, 5.2-inch QHD, 4/32 GB, 2900 mAh, Android 7 to 8; LG confirms Quad DAC | Close hardware relative; SIM unlock supported by carrier is not bootloader unlock. |
| LGV34 (au isai Beat) | LG Japan confirms MSM8996, 5.2-inch WQHD, 4/32 GB, 3000 mAh, Android 7 launch | Close hardware relative with different battery spec; no independently confirmed custom boot. |
| L-01K / LGV35 | Official Lineage l01k yaml explicitly models L-01K/LGV35, MSM8998, versions 22.1/22.2 | Distinct Japanese V30, not evidence about L-01J/LGV34. |
| G7/later | Prior R5 engineering-loader reports, no new exact-target evidence | Not a compatible recovery or authorization route. |

Actual pinned wiki YAML blob IDs:
- h873: 67f446e4356991460ef5816cae4fb0a5c125c5b8
- h870d: deba57a3189310aaa04ee3334971db6af08f6d34
- h830: b24b6a271c1c793829ce0864fecf1f2d49af9105
- h872: b011ed211e7ac58db68aa6fbe15b871ccdbf3eda
- us996d: ea6657c83774476b33538693287cc8f2075d0524
- l01k: e32ddcbc5445e4c07eba7d6a89ae982e9d65d77b

All five checked MSM8996 variants above list the same maintainer group (npjohnson, Simex, basamaryan, Androbots, AShiningRay, ROMSG, Geel); l01k names lifehackerhansol and SGCMarkus. Public project maintainer names establish research contacts, not their consent or availability. No contact or public issue created. Official LG unlock-key service ended 2021-12-31; no exact-model preexisting entitlement or replacement verified.

## 3. Candidate outcomes and safe next evidence

| Candidate | R6 outcome | Remaining evidence |
|---|---|---|
| ANNA-specific engineering authorization | INSUFFICIENT | Documented authorized exact-model service/engineering support or actual reproducible exact-model community result. |
| Related-model custom boot | INSUFFICIENT | Exact X800K/L, H970, L-01J, LGV34 identity and independent successful custom kernel evidence. |
| G6/V20 architecture | STATIC_VERIFIED precedent only | R5 source difference established; no new compatible target authorization. |
| LAF / stock recovery | STATIC_VERIFIED auxiliary DLL provenance; recovery BLOCKED | Trusted compatible LGUP host program and profile, documented authorized restore behavior, exact target build coverage. |
| EDL / early-loader recovery | BLOCKED | Exact-model authorized manufacturer/service rescue support, compatible authenticated recovery tooling. No new verified programmer or device access. |
| Bump/UsU | Historical only | Different generations; no validated ANNA applicability. |
| Official new LG token | unavailable service | No exact model entitlement verified. |

A signed common recovery DLL is not a bootloader unlock key, a programmer, or an independent rescue path. No test of bootloader, LAF or recovery compatibility performed. Do not erase recovery/download mode to try to expose another mode, substitute a loader, infer fuse state, or assume firmware acceptance. Restore of current 20j remains unresolved even though 10h/20a packages and their auxiliary libraries are verified. R4 LG FOSS and Octoplus inquiry drafts remain relevant. Ask for current legitimate exact-model recovery support, host program/version and documentation, not security bypass or keys.

Additional community inquiry draft, for a suitable publicly designated support channel, not sent:

> We are developing a LineageOS 22.2 BSP for our own LG Q8 2017 LGM-X800L (anna_lgu_kr). Verified stock packages 10h/20a are available, while the device currently runs 20j. We have offline ANNA kernel build evidence but no exact-model custom boot or independent restore proof. Is there a documented, reproducible ANNA-family custom-image authorization or supported stock recovery precedent (X800K/L, H970, L-01J, LGV34), with exact model/build and recovery coverage? We would appreciate links to public historical documentation or an authorized service route. We will not request leaked keys, unrelated loader binaries or cross-model flashing instructions.

## 4. Diagnostic recovery readiness — other sessions' evidence, not fresh build

PR #15 W1 HEAD f2c6d865b345d6982b5588f3cb563cba929a9e72, reports/integration/W1-BUILD.md directly read. Reports diagnostic 8 DTBs and msm8996.o compiled, DAP 8 DTBs/objects, independent W1+W2 vmlinux link. No Image.gz-dtb/boot/recovery/OTA packaging by W1 recipe; full Android checkout/build remains blocked. W1 reports storage guard failure before full sync.

PR #14 W2/W3 HEAD 345c962514040ab2335c06b9a6fe3d3aea0824fb, reports/kernel/W2-W3-KERNEL.md directly read. Reports fresh actual linked ANNA vmlinux, unappended Image.gz, eight individual DTBs and actual display functions, not stubs. Existing Image.gz SHA-256 6a4a83dda2fc0b93d6b460c6f0b6605582ab2202b12520b9a1d4d21175d48202 (reported by W2, not rehashed here). All eight candidates remain blocked on SPMI provider/controller and power/thermal policy checks. No install-ready artifact. W0 cannot close these gates.

Do not create a dummy/flashable recovery or label this kernel a bootable image to work around the unknown authorization. Once authorization, power/thermal safety and stock rescue are established and approved, diagnostic recovery acceptance requires correct ANNA board selection, distinct custom kernel identity, display and read-only ADB confirmation, and a verified recovery route. Lineage Recovery suffices later; TWRP not mandatory. W1/W2 offline compile work can continue independently under M policy. Do not change their branches here.

## 5. Final status

- STATIC_VERIFIED: fresh KDZ hashes, four auxiliary file hashes, two DLL Windows Authenticode Valid results; pinned wiki source and official hardware facts; current W1/W2 reports read.
- BLOCKED: exact ANNA unlock/custom recovery/stock recovery, exact 20j original package (retry excluded), matching authorized early rescue tool, actual board/power safety, full Android build.
- NOT_EXERCISED: manufacturer/community correspondence, recovery-tool execution, device access or changes, diagnostic/custom boot or fresh W1/W2 build. No merger/installation approval changes.
- Decision: preserve progress, prioritize validated X800L stock recovery/authorization documentation and material exact-model evidence instead of repeated generic web searches. No proven executable candidate for an exact ANNA test yet.

References:
- Official Lineage metadata pinned: https://github.com/LineageOS/lineage_wiki/tree/3446719771d0bfcd8356ca328b6b15882e414612/_data/devices
- TeamWin LG devices: https://twrp.me/Devices/LG/
- LG Japan L-01J: https://www.lg.com/jp/lg-mobile-phones/feature-phones/l-01j/
- docomo L-01J: https://www.docomo.ne.jp/support/product/l01j/spec.html
- LG Japan LGV34: https://www.lg.com/jp/lg-mobile-phones/lgv34/
- LG unlock service closure: https://9to5google.com/2021/12/06/lg-bootloader-unlock-program-closing/
- W1: https://github.com/Superl3/Q8_Resurrection/blob/f2c6d865b345d6982b5588f3cb563cba929a9e72/reports/integration/W1-BUILD.md
- W2/W3: https://github.com/Superl3/Q8_Resurrection/blob/345c962514040ab2335c06b9a6fe3d3aea0824fb/reports/kernel/W2-W3-KERNEL.md
- R4/R5 reports, S1-S4 evidence, and docs/RECOVERY_PLAN.md.
