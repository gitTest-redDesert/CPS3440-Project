"""Re-run the project experiments in Python. No third-party packages needed."""
import argparse
import csv
import gzip
import hashlib
import json
import platform
import random
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from algorithms import POLICIES
from algorithms.common import batch, group_flights, metrics

ROOT = Path(__file__).resolve().parent


def write_csv(path, rows):
    with path.open('w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def run(trials, output):
    national_path = ROOT / 'data/flights.json.gz'
    with gzip.open(national_path, 'rt', encoding='utf-8') as handle:
        national = json.load(handle)
    nyc = json.loads((ROOT/'data/nyc-flights.json').read_text(encoding='utf-8'))
    rng = random.Random(3440)
    scaling, raw_trials = [], []
    for size in (1000, 10000, 100000, len(national)):
        jobs = national[:size]
        samples = {name: [] for name in POLICIES}
        for algorithm in POLICIES.values():
            batch(jobs, algorithm, 4)
        for trial in range(trials):
            order = list(POLICIES)
            rng.shuffle(order)
            for position, name in enumerate(order):
                start = time.perf_counter()
                rows = batch(jobs, POLICIES[name], 4)
                elapsed = (time.perf_counter()-start)*1000
                if len(rows) != size:
                    raise AssertionError('Incomplete schedule')
                samples[name].append(elapsed)
                raw_trials.append(dict(flights=size, trial=trial+1, order=position+1,
                                       policy=name, milliseconds=elapsed))
                del rows  # Avoid timing disposal of the previous policy's output.
        for name, values in samples.items():
            scaling.append(dict(flights=size, policy=name, median_ms=statistics.median(values),
                                min_ms=min(values), max_ms=max(values)))
        print(f'Finished runtime experiments: {size:,} flights', flush=True)
    quality, scenarios = [], []
    for capacity in (1, 2, 4, 8):
        for name, algorithm in POLICIES.items():
            combined, total_span = [], 0
            for (date, origin), jobs in group_flights(nyc).items():
                rows = algorithm(jobs, capacity)
                scenarios.append(dict(date=date, origin=origin, slots=capacity,
                                      policy=name, **metrics(rows)))
                total_span += max(r['finish'] for r in rows)-min(r['ready'] for r in rows)
                combined.extend(rows)
            summary = metrics(combined)
            del summary['throughput']
            delayed = [r for r in combined if r['priority'] >= 15]
            quality.append(dict(slots=capacity, policy=name, **summary,
                                delayedCount=len(delayed),
                                delayedMeanWait=sum(r['wait'] for r in delayed)/len(delayed),
                                pooledScenarioThroughput=len(combined)/total_span*60))
    output.mkdir(parents=True, exist_ok=True)
    report = dict(environment=dict(python=sys.version, platform=platform.platform(),
                                   processor=platform.processor(), recorded_utc=datetime.now(timezone.utc).isoformat()),
                  method=dict(trials=trials, warmups=1, seed=3440, capacity=4,
                              timed='Grouping, validation, sorting, scheduling and output creation',
                              excluded='File loading, metric calculations, charts and prior output disposal',
                              input_order='Prepared national prefixes in date/origin/readiness/ID order',
                              policy_order='Python random.Random(3440), shuffled within each trial',
                              national_gzip_sha256=hashlib.sha256(national_path.read_bytes()).hexdigest()),
                  scaling=scaling, trials=raw_trials, quality=quality, perScenario=scenarios)
    (output/'benchmarks.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    for name, rows in [('scaling', scaling), ('trials', raw_trials), ('quality', quality), ('scenarios', scenarios)]:
        write_csv(output/f'{name}.csv', rows)
    print(f'Results saved to {output}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--trials', type=int, default=9)
    parser.add_argument('--output', type=Path, default=ROOT/'results')
    args = parser.parse_args()
    if args.trials < 1:
        parser.error('--trials must be positive')
    run(args.trials, args.output)
