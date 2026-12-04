"""Validate project scaffold only; not an Android or device test."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ("PROJECT_SCOPE", "HARDWARE_MATRIX", "SOURCE_LOCK", "BOOT_CHAIN",
        "STOCK_BASELINE", "INTERFACE_CONTRACT", "TEST_MATRIX", "KNOWN_ISSUES")
REQUIRED = ["README.md", "AGENTS.md", ".gitignore",
            ".github/workflows/bootstrap-check.yml"]
REQUIRED += [f"docs/{name}.md" for name in DOCS]
REQUIRED += [f"{path}/README.md" for path in (
    "requests/device-evidence", "requests/interface-changes",
    "requests/device-tests", "reports/bootloader", "reports/kernel",
    "reports/device-tree", "reports/audio", "reports/integration",
    "manifests", "tools", "tests")]
missing = [p for p in REQUIRED if not (ROOT / p).is_file() or not (ROOT / p).stat().st_size]
if missing:
    raise SystemExit("Missing or empty: " + ", ".join(missing))
print(f"Scaffold check: {len(REQUIRED)} required files present; no ROM/device validation.")
