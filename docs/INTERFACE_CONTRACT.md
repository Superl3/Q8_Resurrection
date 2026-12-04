# Session and interface contract
Owner: M. All sessions read current main and record base SHA before work. Branch names below are reserved conventions, not necessarily created.
| Session | Branch | Effort (GPT-6.2) | Responsibility |
|---|---|---|---|
| M | infra/project-bootstrap | High | shared decisions, review, merge |
| S | evidence/stock-baseline | Medium | read-only device evidence |
| A | research/bootloader | Extra High | firmware, boot chain, recovery |
| B | dev/kernel-anna | Extra High | kernel/DTS/defconfig, hardware |
| C | dev/device-anna | High | device tree, vendor, SELinux |
| D | dev/quad-dac | Extra High | ESS/audio HAL and diagnostics |
| E | infra/build-ci | Medium | reproducible build, CI |
| F | integration/bringup | High | integrate, build and analyze |
| T | test/device-validation | Medium | approved device tests |
A-F: web, GitHub and offline build only; no physical device access. S/T coordinate exclusive access, no simultaneous ADB. S/T request separate approval for state changes. M reviews shared files.
Interfaces to establish: kernel config and DTB selection; partition sizes/boot image format; vendor ABI and extraction; DAC ALSA controls, PCM routes and service contract; artifact format and SHA256. All currently unresolved.
Use requests/device-evidence, requests/interface-changes, requests/device-tests. Give unique ID, owner, blocking dependency, procedure, scope/approval, acceptance criterion and evidence format. Reports include base/head SHA, sources, changed files, commands, outcomes, blockers and next steps. Independent work may proceed without guessing blocked values.

## M1 integration freeze (pre-S4)
S owns stock evidence and offline firmware extraction; F owns integration/bringup. A–E snapshots staged together, no hardware gates waived. See [wrap-up](../reports/integration/M1-wrapup.md). C owns product/board/policy packaging; D transforms pinned CAF/LGE source; B owns kernel/DT; A owns image geometry/trust; E owns build/preflight. D's seven-file review (six local configs plus C tracked policy) and C SELinux guard remain required. No duplicate service/policy or legacy QuadDACPanel. S4 uses exact firmware hashes and separate directories; apply only evidence-supported differences. S1 ZIP manifest uses records[].log; E verifier now supports it. No raw stock configs, private vendor or local build output in Git. Distinguish host tests, Android compile and device operation.
