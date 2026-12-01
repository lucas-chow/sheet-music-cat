"""Export the live OpenAPI spec to contracts/backend/openapi.json.

Run through `make export-contracts` (DEV-API-13, DEV-TOOL-16).
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.main import app  # noqa: E402

OUTPUT_PATH = Path(__file__).resolve().parent.parent / "contracts" / "backend" / "openapi.json"


def main() -> None:
    """Write the spec the backend serves."""
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    spec = app.openapi()
    OUTPUT_PATH.write_text(json.dumps(spec, indent=2, sort_keys=True) + "\n")
    print(f"wrote {OUTPUT_PATH.relative_to(Path(__file__).resolve().parent.parent)}")


if __name__ == "__main__":
    main()
