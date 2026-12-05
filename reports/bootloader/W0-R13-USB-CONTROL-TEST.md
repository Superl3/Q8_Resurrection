# W0-R13 — USB transport control test

Parent e8839072bdc17d0c253f9d878315dbbec6275852, PR #12. User reports all attempted special-mode transitions produce the same pattern: ADB disconnects, ordinary Android boot follows, and a slow/delayed charging warning sometimes appears. These are user-reported physical observations, not independently observed screenshots or charging measurements.

Fresh host enumeration at this turn: no authorized Q8 ADB, no matching present LG/Qualcomm/Android boot interface in the filtered PnP list. A separate unrelated ADB device is online. No further reboot or setting change. Charging sysfs probes could not run because Q8 was absent.

R11 verified 20/20 short ADB requests, but that does not establish connector integrity across USB reset, power negotiation, or all plug orientations. R7/R9/R11 standard Fastboot and R12 download-mode requests all lost USB enumeration. A slow charging warning is not specific proof of a failed USB connector, charger IC, or firmware defect: host current limits, cable resistance, charge detection, and mode-transition behavior remain candidates.

Prior S1 observed exact-model I2C devices named anx7688-usbc (6-0028), anx7688_slimport (6-0072), and smb1351-charger (7-001d). Do not infer the failed component or substitute V20 circuit details for ANNA. A historical X800L forum service log dated 2020-05-19 describes download mode switching and initialization, with model mismatch and later server authorization failure; it is historical third-party evidence, not a validated procedure or permission to use a cross-model profile. Source: https://forum.gsmhosting.com/vbb/f799/lgm-x800l-q8-support-request-solved-2382943/

## Proposed controlled test
1. With normal Android, substitute known-good USB-A to USB-C data cable and direct rear motherboard port, no hub. Check connector condition visually. Compare plug orientation; do not bend or force the connector.
2. Independently compare charging warning with known-good wall charger; PC USB charging can be slower by design.
3. Once ADB is restored, capture exact-target read-only USB service and available power-supply properties. Observe ordinary reboot under the same cable/port and physical supervision as a control, only with user approval. Compare Android return, USB re-enumeration and charging symptom against prior mode requests.
4. Only after stable ordinary reboot behavior and independent recovery prerequisites, reconsider a supported service-mode observation using a materially different transport setup. Do not repeat identical reboot sequences or attempt flashing.
5. If charge delay and loss of USB recur across independent cables/ports/host/charger, prioritize physical USB inspection or repair before firmware installation.

No cable substitution, wall charger comparison, ordinary reboot control, component-level diagnosis, or hardware repair performed in this pass. R1-B01 and installation authorization remain BLOCKED. No unlock, reset, flashing, driver changes or PR merge.
