# Request ID: A-001
- Requester / owner: A / S
- Base SHA: ec09080bb763c7b035afa41dc6fe319df8cca653
- Required information: reuse existing S archive first; only fill gaps for per-partition size, logical block size, start sector and parent device (especially xbl/xbl2, aboot, laf and backup aliases); additional already-readable ro.boot properties related to security or rollback, excluding identifiers.
- Reason: compare stock GPT geometry and firmware metadata without guessing; recovery remains blocked.
- Proposed procedure: inspect existing sanitized observations first. If absent, ordinary shell read-only sysfs metadata and targeted properties, no raw partition dumps or privilege escalation. Record missing/denied as BLOCKED.
- Read-only: yes, no reboot or mode transition. Approval: existing S scope only.
- Acceptance: per-alias table with byte units, sector units, parent and source; explicitly distinguish absent/denied values. Do not include serials or unique GUIDs.
- Evidence: sanitized summary plus local hash references; no raw logs or firmware.
- Status: BLOCKED / deferred. S2 finished; do not repeat collection. First resolve geometry through local KDZ/DZ/GPT and existing S archive. Request only genuinely missing evidence via M when necessary. No new device actions authorized.
