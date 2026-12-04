# Offline boot analysis
Run from repository root, on local extracted files only.
- python3 tools/boot-analysis/inspect_images.py inventory /local/20j --model X800L --build X800L20j
- Redirect JSON to local reports for 10h and 20j, then python3 tools/boot-analysis/inspect_images.py compare /local/10h.json /local/20j.json
- python3 tools/boot-analysis/gpt.py /local/primary-gpt.bin --sector-size 4096 --compare-x800l (example sector size ONLY; use independently established actual geometry).
- python3 -m unittest discover -s tests -p test_bootloader_offline.py -v

Inventory supports raw <partition>.img/.bin or <numeric LUN>.<partition>.img/.bin. Do not rename chunks to images; reconstruct actual partitions first. Unknown LUN remains unknown. Reports identify hashes, structural candidates and capacities. ELF checks are not full ELF validation; legacy boot layout does not resolve DTB/header variant or authenticate signatures. Primary GPT CRC does not verify backup GPT or actual device mapping. Only boot and recovery capacities known. Static success never authorizes boot, flash or downgrade.

## DTB candidates for B
Run `python3 tools/boot-analysis/scan_dtb.py /local/boot.img --extract-dir /local/new-dtbs` on a reconstructed image. Same for recovery or a standalone DT blob. See [DTSpec chapter 5](https://devicetree-specification.readthedocs.io/en/stable/flattened-format.html). Raw FDT v17 candidates only; bounded 128 MiB input and 16 MiB candidate. No decompression, QCDT table/board matching, or overlay handling. Report root model/compatible, Qualcomm board-id/msm-id cells and ES9218 node evidence. Address 0x48 is a candidate only if the parent explicitly has one address cell. Runtime bus 6 is not a DTS contract. Validate candidates with dtc offline and compare board selection against stock evidence before B uses any wiring. Keep carved blobs local. Synthetic fixtures are not evidence of stock wiring.
