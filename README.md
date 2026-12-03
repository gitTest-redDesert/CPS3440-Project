**SCHEDULING OPTIMIZATION SYSTEM**

**TEAM MEMBERS:** Oliver Oconer, Daksh Chauhan, Prince Roy Emon, Joseph Tran

**COURSE:** CPS 3440 – Analysis of Algorithms

**SEMESTER:** Fall 2026

**INSTRUCTOR:** Brian Harley

---

**PROJECT OVERVIEW**

This project utilizes a real-world airline dataset to compare three scheduling algorithms: First Come, First Served (FCFS/FIFO), Shortest Job First (SJF), and Priority Scheduling. The algorithms are evaluated using several performance metrics, including waiting time, turnaround time, throughput, fairness, and runtime as the workload increases.

The Airline Scheduling Optimization System demonstrates how different scheduling algorithms perform when managing airline flight operations. The project uses actual airline records to simulate flight scheduling and compare the results of different scheduling policies.

The website contains separate pages for the problem overview, dataset, algorithms, solution, data visualization, results, and technologies used. Users can select an airport, date, and capacity, generate schedules, compare scheduling policies, and export results.

The website is developed using JavaScript. This Python project provides separate algorithm implementations, testing, and performance experiments without modifying the existing website or its hosting configuration.

**DATA AND SCHEDULING RULES**

The project uses the Bureau of Transportation Statistics (BTS) January 2024 Reporting Carrier On-Time Performance dataset. After removing cancelled and diverted flights, the dataset contains 525,370 flight records.

The website and scheduling quality experiments use 30,705 flights from three New York airports:

- John F. Kennedy International Airport (JFK)
- LaGuardia Airport (LGA)
- Newark Liberty International Airport (EWR)

The three scheduling algorithms follow these rules:

1. **First Come, First Served (FCFS/FIFO):** Selects the flight that becomes ready first.
2. **Shortest Job First (SJF):** Selects the ready flight with the shortest service duration.
3. **Priority Scheduling:** Selects the ready flight with the largest recorded departure delay.

Ties are resolved using readiness time and source-row ID. Flights cannot interrupt service that is already in progress.

Each airport-day is scheduled separately. Flight readiness is calculated using scheduled departure time plus signed departure delay, while taxi-out minutes represent the service duration. The default simulation uses four available slots.

These results represent simplified scheduling simulations and should not be interpreted as predictions of actual airport delay savings. SJF also uses historical service durations, which a real-time scheduling system would need to estimate.

**FILE OVERVIEW**

The Python project contains the following files and directories:

- `algorithms/fcfs.py` – FCFS queue and scheduling function.
- `algorithms/sjf.py` – SJF heap and scheduling function.
- `algorithms/priority.py` – Priority heap and scheduling function.
- `algorithms/common.py` – Shared event loop, validation, grouping, and metrics.
- `algorithms/__init__.py` – Makes the three algorithms available for import.
- `demo.py` – Runs the website's JFK example for January 10, 2024.
- `tests/test_algorithms.py` – Contains known examples, edge cases, and randomized reference tests.
- `benchmark.py` – Runs runtime and schedule-quality experiments.
- `check_website_match.py` – Compares Python schedules with the JavaScript reference.
- `reference/scheduler.js` – Unchanged copy of the website scheduler.
- `reference/check.cjs` – Runs the JavaScript reference for comparison.
- `data/nyc-flights.json` – Prepared NYC flight records.
- `data/flights.json.gz` – Compressed national flight records.
- `data/metadata.json` – Dataset source, checksum, and preparation counts.
- `scripts/download_data.py` – Downloads and verifies the original BTS archive.
- `scripts/prepare_data.py` – Rebuilds prepared data without editing website files.
- `results/RESULTS.md` – Explanation of the Python findings.
- `results/benchmarks.json` – Complete benchmark results, settings, and computer information.
- `results/scaling.csv` – Runtime summaries by input size.
- `results/trials.csv` – Individual runtime measurements.
- `results/quality.csv` – Overall NYC metrics by policy and capacity.
- `results/scenarios.csv` – Metrics for each airport-day.
- `results/verification.txt` – Test and comparison logs.
- `README.md` – Project overview and instructions.
- `SHA256SUMS.txt` – File checksums for the package.
- `.gitignore` – Excludes temporary Python files and raw downloads from Git.

**TESTING AND RESULTS**

Nine test methods passed, including 1,200 randomized comparisons against an independent reference implementation. All 368,460 checked flight schedules matched the JavaScript implementation.

The benchmarks include one warm-up run and nine measured trials across four input sizes, reaching up to 525,370 flights.

With four scheduling slots:

- **SJF** reduced mean simulated waiting time by 30.7% compared to FCFS, although it produced a higher P95 waiting time.
- **Priority Scheduling** reduced additional waiting time for the already-delayed group by 85.1%.
- **FCFS** recorded the lowest median Python runtime in this benchmark.

Python execution times are measured separately from the website's JavaScript execution times.

All three algorithms have O(n log n) time complexity and O(n) space complexity for fixed capacity, including sorting.

**RUNNING AND UPLOADING THE PROJECT**

The project requires Python 3.10 or newer. No additional Python packages are required.

The following commands can be used to run the project:

- `python demo.py` – Runs the scheduling demonstration.
- `python -m unittest discover -s tests -v` – Runs the test suite.
- `python benchmark.py` – Runs performance benchmarks.
- `python benchmark.py --output results-new` – Saves new benchmark results without replacing the existing results.
- `python check_website_match.py` – Compares Python results against the JavaScript reference. Node.js is required for this comparison.

**GITHUB UPLOAD INSTRUCTIONS**

Upload the entire Python project folder as `python-project` inside the existing GitHub repository.

Keep all algorithm files and supporting directories together. The existing `index.html` file and GitHub Pages settings should remain unchanged.

The professor can access the existing website using the same GitHub Pages link and review the additional Python implementations, tests, benchmarks, and results directly in the repository.
