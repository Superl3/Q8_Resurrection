# Boot chain
Owner: A. Status: BLOCKED — exact model, firmware, partition map, unlock and recovery not verified.
Investigate boot ROM → early loaders → aboot → boot/recovery, signing, rollback, verified boot and LAF/download mode from stock evidence. Record component hashes, dependencies and observed vs inferred behavior. Compare model-specific images offline; never assume V20 loaders compatible.
Before any write: identify exact model/build, verify backup and recovery path, document failure modes and obtain explicit user approval. No flash instructions are authorized by this document.
