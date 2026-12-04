# Boot chain
Owner: A. Status: BLOCKED — custom boot and recovery unverified.
Stock identity established by [baseline](STOCK_BASELINE.md): LGM-X800L / anna / X800L20j, Android 8.0. Reported green, enforcing, flash.locked=1. Observed xbl/xblbak, xbl2/xbl2bak, aboot/abootbak, laf/lafbak, boot and recovery/recoverybak aliases. boot 40,960 KiB; recovery 41,472 KiB; system 5,726,208 KiB. Full GPT offsets, image contents, signature/rollback state and rescue path still unverified.
Investigate boot ROM -> early loaders -> aboot -> boot/recovery, signing, rollback, verified boot and LAF/download mode from stock evidence. Record component hashes, dependencies and observed vs inferred behavior. Compare model-specific images offline; never assume V20 loaders compatible.
Before any write: identify exact model/build, verify backup and recovery path, document failure modes and obtain explicit user approval. No flash instructions are authorized by this document.
