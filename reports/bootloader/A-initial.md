# A initial offline deliverable
Base ec09080bb763c7b035afa41dc6fe319df8cca653; S evidence 585965cb8f5688ef709c449137b2fd3da99b92e7 (both evidence documents unchanged at PR #2 head be8ef90b750ac532b14f7c275d257dc98b086eda).
Read AGENTS and all common documents. No device connection or state changes. Work on research/bootloader, not S branch.

Implemented: KDZ V1/V2 inventory and DZ extraction, metadata comparison, boot/ELF structural inventory and hash comparison, primary GPT CRC and geometry checks, synthetic test suite and CI. External extractor pinned; no real extraction, no full DZ decompressor authored. Research docs and two S requests added.
 
| Check | Status |
|---|---|
| Stock identity, lock properties and two sizes | VERIFIED_ON_DEVICE (S observations only) |
| Firmware catalog entries | STATIC_VERIFIED (listing only) |
| KDZ acquisition / full image comparison | BLOCKED |
| Synthetic tool tests | IMPLEMENTED_UNTESTED until CI result linked |
| Actual signature / rollback / recovery | BLOCKED |
| Custom boot / recovery | BLOCKED |
| Device access by A | NOT_EXERCISED |
 
Network barrier: container git ls-remote to github.com failed DNS; web mirror download gated by captcha; no original firmware available. No claim of manufacturer authenticity. No full ROM build or device testing.
