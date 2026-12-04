# M1 — A–E integration checkpoint (pre-S4)
Date: 2026-12-05 KST. Base `5630d137f0840e175a5a0065be1259c64c4ffa01`. Target LineageOS 22.2 / Android 15, X800L first. Source staging checkpoint, not an installable ROM.

| Session | Exact frozen head | Observed result |
|---|---|---|
| A | `93e6b40afa7fcbf192fa8b7a0d2d23fad7b518d4` | KDZ V3, paired GPT, embedded-cert signature inspection; CI 47377866474 success. Unlock/recovery BLOCKED. |
| B | `7168bd3f819157745c928cd65588e663dea69f77` | ANNA selection and ES9218 phandle staging; offline CI 47361257833 and reference workflow 47361241484 success. Actual anna build absent; head predates S3. |
| C | `9470dc79688d8913e8f9fc6228d19c2f5198273a` | Gated board/product/audio policy and ELF audit; CI 47361645663 success. Head predates S3; no actual Android compile. |
| D | `a70ff2353d50b4510ca3c222024e18910bc74b24` | S3 merge, guarded DAC source transform; host/pinned checks 47376598371 success. No actual 10h/20a route review or Android HAL build. |
| E | `693bbc67a3aa9d9872ed7e2e7f516fe3d09e32e1` | S3 merge; fast validation 47378743384 fails on public firmware paths; component preflight blocked without approved inputs. |

Changes collected using GitHub compare against exact main, distinct paths: A 21, B 22, C 36, D 22, E 16 (117 files before M edits). Preserve original commits/branches. Stage integration/bringup, no feature activation or closing original PRs. M updates development source pins, shared contracts, E public firmware path guard and S1 log schema and regression fixtures. Aggregate CI required; individual checks are not aggregate verification.

## F handoff and release blockers
- A: compare 10h/20a boot header, signatures and loader trust after S4. Exact 20j recovery and unlock BLOCKED. Never flash/downgrade.
- B: use S3/S4 DTBs and real IKCONFIG; reconcile board ID, panel, power, SD0/SD1 link; compile actual anna kernel and DTBs. No guessed wiring.
- C: real vendor dependency closure, ABI, partition and boot contracts; verified common Android 15-compatible vendor and private anna files. Reviewed board/product, fstab/init, VINTF/SELinux.
- D: compare 10h/20a with 20j recovered XML and pinned CAF; seven-file hash review, safe routes, actual Android HAL build. No forced high gain or native 44.1 changes before baseline.
- E/F: workspace capacity, toolchain, fully resolved manifest; component builds then full ROM. Verify actual S1 ZIP locally; S3/S4 firmware evidence locally. No managed runner before approval. Component preflight remains intentionally blocked until actual approved profile exists.
- T: only after independent recovery path verification and explicit approval. No device operation in M1.

After S4, review changed partitions, DTB/ABI/audio differences once and update affected contracts. Avoid broad repeated research. F can compile immediately where real inputs allow, independently of A recovery research.
