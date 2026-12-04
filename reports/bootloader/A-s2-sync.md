# A / S2 synchronization
Base: main 1a54bae998d152f131c1bc57de8a485bb8ba26a9; original A 88ce10f4566f21897248a1f1bcaad32ee73cc277; two-parent merge 38ea1f07a9ee1313afdb243ba63a3f928beacc25. Read all six requested documents and AGENTS, scope, source lock, interface contract, BOOT_CHAIN. Preserved every S2 document; only BOOT_CHAIN needed content reconciliation.
Previous A synthetic CI: 10 tests passed, run 47360102368 (historical).
New implementation: offline raw FDT v17 scanner with structural bounds, reservation terminator, token balance, string offsets, SHA-256 and optional local candidate carving. Root model/compatible and Qualcomm board/SoC cells plus ES9218 nodes/reg are recorded. No selected DTB, no driver binding or bus number inferred. S2 confirms runtime binding/address, not DT layout.
External KDZTool pinned build CI added, no proprietary data in CI. Build outcome must be checked on exact revision.
Remaining: actual KDZ files, extracted images, signing and rollback state, LGUP support, independently verified recovery, custom boot all BLOCKED. Local container still cannot resolve github.com. No real device access or additional stock collection by A.

## Verification and research follow-up
- [CI 47360717766](https://github.com/Superl3/Q8_Resurrection/actions/runs/47360717766), source fabe5d5febed10bbf609ea804d04472647c843b0: synthetic job 145137167065 passed 10 legacy + 6 DTB tests. STATIC_VERIFIED for tested synthetic scope only.
- External service research found historical 10h/20j LAF 1.1 reports and advertised X800L full-flash read support, but model mismatch and authorization failures on 20j; no proven recovery. Details in RECOVERY_PLAN and UNLOCK_FEASIBILITY. Manufacturer unlock issuance ended 2021-12-31; no X800L key confirmed.
- Official LG Open Source product portal exists (https://opensource.lge.com/product), but exact X800L source archive not found in indexed results; no exact source SHA or download claim.
