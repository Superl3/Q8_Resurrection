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

## X800L-specific historical external evidence
- [2018/2020 service forum thread](https://forum.gsmhosting.com/vbb/f799/lgm-x800l-q8-support-request-solved-2382943/): third-party logs report LAF 1.1 on X800L10h and X800L20j (MSM8996, LGU, board label rev_10 on those samples). The 2020 Octoplus 3.0.2 log reports download-mode recognition and boot/partition read attempts, with model-ID mismatch and server authorization failure. No successful full restore or custom boot established. These are untrusted historical observations on other handsets; never copy personal identifiers from the source or infer the user's PCB revision.
- [Octoplus/Octopus LG 2.8.4 announcement](https://gsmserver.com/en/updates/octoplus-octopus-box-lg-software-v-2-8-4-is-out/) advertises X800L Read Full Flash; this is a possible authorized service recovery/backup lead, not proof that service, authorization, tool or restore still works. Their "direct unlock" label is not evidence of bootloader unlock. No purchase, installation or invocation.
- [LGUP command-line reference](https://www.hovatek.com/forum/thread-38365.html) requires a model-compatible DLL. KDZ embedded DLL may be inspected offline (hash, PE metadata, Authenticode verification where available); do not execute unknown executables. No matching X800L LGUP installation or driver validated.
- Do not use another model profile. Preserve existing A-002 approval gate; prioritize KDZ metadata and DLL offline. A-001 deferred until genuinely missing evidence remains.
