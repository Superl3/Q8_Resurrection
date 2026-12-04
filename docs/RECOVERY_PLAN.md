# Recovery plan
Status: BLOCKED. This is a decision gate, not a flashing procedure.

| Failure class | Candidate recovery | Required proof | State |
|---|---|---|---|
| Android fails, boot chain intact | stock recovery or LG download mode | X800L-specific access and matching stock package | BLOCKED |
| Boot/recovery image rejected | intact download mode and validated stock restore | LGUP recognition, model support, rollback compatibility | BLOCKED |
| LAF damaged | independent authorized service recovery | exact X800L supported tool and recovery image | BLOCKED |
| Early loader or GPT failure | manufacturer service or supported EDL | verified device-specific recovery programmer and layout | BLOCKED |
| X800K/H970/L-01J/V20/G5/G6 | independently validated model recovery | not usable as X800L rescue evidence | NOT_EXERCISED |

LGUP availability on a host is insufficient. Require exact tool version, source, DLL matching X800L, driver provenance, read-only recognition, stock package identity, documented restore coverage and known failure modes. EDL enumeration alone is insufficient. No matching programmer or proven full restore currently available. Backup aliases are not a tested backup mechanism. Preserve user data, unique calibration and radio data; do not publish or overwrite them.

S may collect ordinary read-only observations under existing scope. Download Mode, reboot and EDL require separate approval; this PR authorizes none. A stays offline. M reviews and T alone runs approved tests after recovery gate is satisfied.
