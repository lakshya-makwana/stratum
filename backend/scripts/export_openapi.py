import json
import sys
from pathlib import Path

from app.main import create_app

destination = Path(__file__).resolve().parents[2] / "frontend/openapi.json"
content = json.dumps(create_app().openapi(), indent=2, sort_keys=True) + "\n"
if "--check" in sys.argv:
    if not destination.exists() or destination.read_text() != content:
        sys.exit("OpenAPI contract is stale. Run make api-types.")
else:
    destination.write_text(content)
