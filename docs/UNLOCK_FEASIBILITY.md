# Unlock feasibility
Status: BLOCKED. Target X800L20j only. No validated unlock path.

| Candidate | Required evidence | Decision |
|---|---|---|
| Manufacturer unlock | documented X800L entitlement and supported mechanism | BLOCKED; none established |
| V20 DirtySanta | exact affected model/build, relevant vulnerability and trust chain, compatible recovery | BLOCKED; V20 precedent is not X800L evidence |
| Earlier X800L firmware | verified 10h and 20j contents, rollback policy and recovery | BLOCKED; Android version alone proves nothing |
| LAF research | protocol and model-specific support, preserved recovery | BLOCKED; no proven X800L compatibility |
| EDL recovery | exact trusted programmer, hardware configuration and service access | BLOCKED; no verified programmer |
| G5/G6 precedent | exact model-specific support and source evidence | comparison only |
| H970/X800K/L-01J | independently verified images and model boundaries | comparison only |

References for research, not execution:
- [V20 historical DirtySanta discussion](https://xdaforums.com/t/ls997-vs995-h910-dirtysanta-bootloader-unlock-and-root-guide.3519410/)
- [Lekensteyn/lglaf](https://github.com/Lekensteyn/lglaf/tree/7eeac45d2258df5e7eb20916781a62bc728b00d3), remote master SHA verified; license and X800L support not established.
- [qualcomm/qdl](https://github.com/qualcomm/qdl/tree/8d89666ca71c0ab72f2a39043c919b5ed6e6a0ea), remote master SHA verified; license and X800L support not established.

Static evidence must distinguish container checksum, image signature, certificate trust, runtime lock, dm-verity, and rollback metadata from hardware rollback state. Equal DZ rollback fields do not authorize downgrade. No model-specific exploit, loader substitution, or unlock execution is implemented. No claims of cross-model compatibility.

## Updated research findings
LG's developer-key issuance ended on 2021-12-31 KST (historical LG notice reproduced by [9to5Google](https://9to5google.com/2021/12/06/lg-bootloader-unlock-program-closing/) and [Android Authority](https://www.androidauthority.com/lg-phone-bootloader-unlock-key-3071410/)). No X800L eligibility or existing device-specific key established. Official new-key issuance is not a viable assumed path.
Third-party service logs report X800L LAF 1.1 on V10h and V20j; recognition and security-related service functions do not prove bootloader unlocking. See RECOVERY_PLAN for source and failure details. Do not confuse SIM/network unlock with verified boot unlock. Do not import cross-model instructions or write security partitions.
