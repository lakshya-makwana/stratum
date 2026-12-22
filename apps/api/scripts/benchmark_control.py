import json
from pathlib import Path

import pandas as pd

from app.adapters.site_operations import adapt
from app.analytics.cost_control import cost_control
from app.synthetic import Config, generate

df, plans, snapshots = adapt(generate(Config()))
end = df.occurred_on.max().date()
sites = cost_control(df, pd.DataFrame(plans), pd.DataFrame(snapshots), end, 0.05)
planted = ["Site 1", "Site 2"]
flagged = [s.entity for s in sites if s.status == "overrun"]
result = {
    "source": "Synthetic contractor operations",
    "seed": Config().seed,
    "as_of": str(end),
    "tolerance": 0.05,
    "sites": len(sites),
    "planted": planted,
    "flagged": flagged,
    "matches": len(set(flagged) & set(planted)),
}
Path("../../docs/results/control.json").write_text(json.dumps(result, indent=2) + "\n")
