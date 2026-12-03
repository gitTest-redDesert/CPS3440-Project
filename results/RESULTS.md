# PYTHON EXPERIMENT RESULTS

These are new measurements from the Python code in this folder. The website and presentation still use the earlier JavaScript runtime measurements. Schedule-quality results match because both versions use the same policies and data.

## RUNTIME

Run recorded (UTC): 2026-12-03T00:41:03.669085+00:00
Python: 3.12.16
System: Windows-11-10.0.26300-SP0
Processor: AMD64 Family 25 Model 80 Stepping 0, AuthenticAMD

One warm-up and nine measured trials per policy and input size. Values below are median milliseconds. File loading and metric calculations are outside the timer.

| Flights | FCFS | SJF | Priority |
| --- | --- | --- | --- |
| 1,000 | 2.31 | 2.72 | 2.67 |
| 10,000 | 24.34 | 27.54 | 27.69 |
| 100,000 | 270.45 | 314.29 | 319.08 |
| 525,370 | 1482.34 | 1663.51 | 1689.28 |

These are timings on one computer, not a promise about another machine. All three versions include sorting; heap policies also maintain the waiting order. The national input grows mostly by adding airport-day scenarios. The raw trials and their shuffled execution order are in trials.csv.

## SCHEDULE QUALITY

30,705 NYC flights, 93 independent airport-day scenarios, four simulated slots. Waiting times are simulated queue minutes, not observed airport delays.

| Policy | Mean wait | P95 wait | Already-late group mean wait |
| --- | --- | --- | --- |
| FCFS | 473.18 | 1,405 | 728.98 |
| SJF | 328.11 | 1,454 | 382.18 |
| Priority | 474.35 | 1,515 | 108.79 |

SJF lowers overall mean wait by about 30.7% compared with FCFS, but its P95 is higher. Priority lowers the already-late group's mean extra wait by about 85.1%, while its overall mean does not improve. The already-late group contains 6,453 flights with recorded departure delay of at least 15 minutes. No rule wins every measure.

The long waits come from the constrained four-slot model and taxi-out service proxy. Do not present these as forecast delay savings. The CSV files also include capacities 1, 2, and 8 so that the effect of this assumption can be checked.

## CHECKS

- Nine unit test methods passed, including 1,200 randomized comparisons with an independent scan-based scheduler.
- All 368,460 NYC schedule records across three policies and four capacities matched the preserved JavaScript scheduler.
- All 12 policy/capacity quality summaries matched the original benchmark output within floating-point tolerance.
- Rebuilding from the verified BTS archive produced identical prepared national data, NYC data, and metadata.
- The original JavaScript scheduler files and single-file website were unchanged.

Full check output is in verification.txt. Run instructions and model definitions are in the README.
