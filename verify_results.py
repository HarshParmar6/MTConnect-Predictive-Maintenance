"""Recompute the cell comparison directly from the two archived CSV logs."""
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MACHINES = ("CNC1", "CNC2", "ASSEMBLY")
STATES = ("ACTIVE", "DOWN", "MAINTENANCE")


def audit(policy):
    groups = defaultdict(list)
    with (ROOT / f"mtconnect_sim_cell_{policy}.csv").open(newline="") as f:
        for row in csv.DictReader(f):
            if row["strategy"] != policy or row["execution_state"] not in STATES:
                raise ValueError((policy, row))
            groups[row["machine_id"]].append(row)
    if set(groups) != set(MACHINES):
        raise ValueError("Unexpected station coverage")
    totals = Counter()
    start = datetime(2025, 1, 1, 8)
    for station in MACHINES:
        rows = sorted(groups[station], key=lambda r: r["timestamp"])
        if len(rows) != 2400:
            raise ValueError((station, "expected 2400 observations"))
        counts = Counter()
        for i, row in enumerate(rows):
            if datetime.fromisoformat(row["timestamp"]) != start + timedelta(minutes=i):
                raise ValueError((station, i, "missing or duplicate minute"))
            if row["cycle_complete"] not in ("0", "1"):
                raise ValueError((station, i, "invalid cycle flag"))
            counts[row["execution_state"]] += 1
            counts["cycles"] += int(row["cycle_complete"])
            if counts["cycles"] != int(row["part_count"]):
                raise ValueError((station, i, "cumulative part count"))
        totals.update(counts)
        if station == "ASSEMBLY":
            totals["assembly"] = counts["cycles"]
        print(policy, station, *(counts[k] for k in (*STATES, "cycles")))
    return totals


if __name__ == "__main__":
    print("policy station active down maintenance cycles")
    base, pred = audit("baseline"), audit("predictive")
    print("metric baseline predictive change")
    for result in (base, pred):
        result["inactive"] = result["DOWN"] + result["MAINTENANCE"]
    for metric in (*STATES, "inactive", "cycles", "assembly"):
        print(metric, base[metric], pred[metric], pred[metric] - base[metric])
    print(f"DOWN reduction: {100*(1-pred['DOWN']/base['DOWN']):.2f}%")
    print(f"Assembly change: {100*(pred['assembly']/base['assembly']-1):+.2f}%")
