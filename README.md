# MTConnect | Predictive maintenance in a simulated machining cell

**What changed when the cell scheduled maintenance before failure?** Across two simulated runs, unplanned downtime fell **32.58%**, while assembly completions rose **30%**. Planned maintenance took 90 machine-minutes more than the unplanned downtime it offset. The cell therefore spent slightly less time active overall.

This repository contains the event logs and analysis from the cell-level case study for ASME MSEC 2026 paper **MSEC2026-182935**, *MTConnect-Driven Digital Twin for Predictive Intelligence and Resilient Shop-Floor Operations*.

[Run the audit](#reproduce-the-comparison) · [Baseline log](./mtconnect_sim_cell_baseline.csv) · [Predictive log](./mtconnect_sim_cell_predictive.csv)

![Baseline and predictive strategies compared across 7,200 machine-minutes each](./cell_time.svg)

## What the logs show

| Measure | Reactive baseline | Predictive | Change |
| --- | ---: | ---: | ---: |
| Unplanned downtime, machine-minutes | 6,170 | 4,160 | −2,010 |
| Planned maintenance, machine-minutes | 0 | 2,100 | +2,100 |
| Total inactive machine-minutes | 6,170 | 6,260 | +90 |
| Active machine-minutes | 1,030 | 940 | −90 |
| Completed cycles across all stations | 197 | 185 | −12 |
| Assembly completions | 50 | 65 | +15 |

**Why did the two production counts move in opposite directions?** The all-station count includes intermediate machining operations. CNC1 completed 71 fewer cycles, CNC2 completed 44 more, and assembly completed 15 more. A question about output at the final station calls for the assembly count.

| Station | Active minutes | Down minutes | Planned minutes | Completed cycles |
| --- | ---: | ---: | ---: | ---: |
| CNC1 | 656 → 300 | 1,744 → 0 | 0 → 2,100 | 131 → 60 |
| CNC2 | 68 → 244 | 2,332 → 2,156 | 0 → 0 | 16 → 60 |
| Assembly | 306 → 396 | 2,094 → 2,004 | 0 → 0 | 50 → 65 |

Each arrow goes from baseline to predictive. CNC1 spent 87.5% of the predictive run in planned maintenance. A useful follow-up experiment would vary the maintenance trigger and duration on CNC1 while tracking final assembly output.

## Digital twin workflow

The study simulated two CNC machines and one assembly station. The reactive policy waits for a failure. The predictive policy uses an age-based wear-risk proxy to trigger maintenance. The diagram separates the upstream study design from the analysis available here.

```mermaid
flowchart TD
    A["Simulated machining and assembly cell"] --> B["Reactive policy"]
    A --> C["Predictive policy using wear risk"]
    B --> D["Baseline event log"]
    C --> E["Predictive event log"]
    D --> F["Check timestamps, states and cycle counters"]
    E --> F
    F --> G["Compare station activity and assembly output"]
```

The logs contain a reduced set of MTConnect-style fields. They are synthetic CSV observations. The original simulator, trained predictors and a live MTConnect connection are outside this repository.

## Measurement rules

Each row represents one station-minute. The manuscript describes five eight-hour shifts. Each CSV stores the equivalent 40 hours on a continuous clock from 2025-01-01 08:00 through 2025-01-02 23:59. The timestamps do not mark five separate calendar days.

- Count `DOWN` rows for unplanned downtime and `MAINTENANCE` rows for planned time. Alarm flags alone do not measure outage duration.
- Sum `cycle_complete` for each station. The verifier checks the running sum against `part_count` at every minute.
- The percentage reduction in unplanned downtime is $100(6170-4160)/6170$. The change in assembly completions is $100(65-50)/50$.

### Interpreting OEE

The manuscript reports average overall equipment effectiveness (OEE) of **0.14 and 0.42**. Its calculation excludes planned maintenance from planned production time and assumes quality equals one.

$$
\mathrm{OEE}=\frac{T_{\mathrm{active}}}{T_{\mathrm{scheduled}}-T_{\mathrm{planned}}}
\times\frac{t_{\mathrm{ideal}}N}{T_{\mathrm{active}}}\times Q
$$

The logs omit the nominal ideal cycle times needed to reproduce the performance factor. The verifier therefore reports observed counts and durations only. These two runs cannot establish a general improvement across machines or operating conditions.

## Reproduce the comparison

Run from the repository root with Python 3.8 or newer. Both scripts use only the standard library and leave the CSVs unchanged.

```bash
python summarize.py
python verify_results.py
```

[verify_results.py](./verify_results.py) checks the expected stations, minute-by-minute coverage, policy names, execution states and cumulative counts across 14,400 rows. It prints each station's results and finishes with the following lines.

```text
DOWN reduction: 32.58%
Assembly change: +30.00%
```
