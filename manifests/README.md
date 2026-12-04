# Manifest roles

- upstream-candidates.json: pinned upstream reference inventory, not approval.
- device-anna-reference.xml: historical F reference.
- local/anna.xml: actual repo local manifest for the LineageOS 22.2 root pinned in sync.sh. Extend-project is intentional; it is not a flattened lock.
- .q8-base-resolved.xml: generated in the local Android workspace only after full pristine sync. Store reviewed, portable lock for subsequent replay. Do not claim a full lock from a subset sync.
- Actual downstream manifests are evidence; local reconstructed commits require exact project/patch replay, not a floating upstream branch.
- manifests/resolved.xml and build-profile.json: release-only approved inputs; intentionally absent. No approval is fabricated by development.
