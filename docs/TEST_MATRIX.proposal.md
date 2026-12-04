# E test matrix proposal

M/E/T review before modifying shared TEST_MATRIX.md. All device tests remain owned by S/T.

| ID | Acceptance | Initial status |
|---|---|---|
| CI-01 | Existing bootstrap and new fast checks on exact head, run ID | IMPLEMENTED_UNTESTED |
| CI-02 | Negative synthetic tests reject floating manifest, archive mismatch and restricted files | IMPLEMENTED_UNTESTED |
| CI-03 | Integrated DTS preprocessor + dtc using B's actual source/flags | BLOCKED |
| CI-04 | M-approved flattened lock, clean exact revisions, vendor hash verification | BLOCKED |
| BUILD-K | Approved anna kernel config and actual kernel output SHA | BLOCKED |
| BUILD-D | m nothing succeeds for actual anna product | BLOCKED |
| BUILD-A | D-approved HAL/service targets compile | BLOCKED |
| BUILD-01 | Actual pinned ROM target and local artifact SHA | BLOCKED |
| EVID-01 | S-provided schema/fixture and real archive hashes verified locally | BLOCKED |
| PERF-01 | Paired workload and units for stock/custom metrics | NOT_EXERCISED |

Every record: exact project/manifest SHA, toolchain, command, run ID, raw evidence local reference and hash, status, blocker. Successful synthetic test or preflight never proves hardware.
