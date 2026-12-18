# MTConnect simulation | Maintenance and production

Run `python summarize.py` with Python 3 to compare two archived simulation logs. Each contains 2,400 one-minute observations for each of two CNC machines and one assembly station.

| Measure | Baseline | Predictive |
| --- | ---: | ---: |
| Unplanned downtime in machine-minutes | 6,170 | 4,160 |
| Maintenance in machine-minutes | 0 | 2,100 |
| Completed cycles across all stations | 197 | 185 |
| Completed assembly cycles | 50 | 65 |

Unplanned downtime fell by 32.6%. Including scheduled maintenance, total inactive time increased by 90 machine-minutes. Counting cycles across all stations includes intermediate operations.

The summary script was added for this archive. The original simulation engine and trained predictors are absent. The logs describe a simulated cell.
