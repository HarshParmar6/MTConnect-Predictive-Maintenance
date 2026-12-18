"""Summarize archived simulation logs without rerunning the simulator."""
from pathlib import Path
from collections import Counter
import csv

root = Path(__file__).resolve().parent
for strategy in ("baseline", "predictive"):
    with (root / f"mtconnect_sim_cell_{strategy}.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    keys = {(r["machine_id"], r["timestamp"]) for r in rows}
    if len(keys) != len(rows) or any(r["strategy"] != strategy for r in rows):
        raise ValueError(f"Unexpected or duplicate records in {strategy}")
    states = Counter(r["execution_state"] for r in rows)
    cycles = Counter(r["machine_id"] for r in rows if int(r["cycle_complete"]) == 1)
    print(strategy, dict(states), dict(cycles), "total cycles", sum(cycles.values()))
