"""Optional integration check: requires Node.js, but does not modify the website."""
import json
import subprocess
from pathlib import Path
from algorithms import POLICIES
from algorithms.common import batch

ROOT = Path(__file__).resolve().parent

if __name__ == '__main__':
    data = ROOT/'data/nyc-flights.json'
    jobs = json.loads(data.read_text(encoding='utf-8'))
    completed = subprocess.run(['node', str(ROOT/'reference/check.cjs'), str(data)],
                               check=True, capture_output=True, text=True)
    checked = 0
    for line in completed.stdout.splitlines():
        expected = json.loads(line)
        rows = batch(jobs, POLICIES[expected['policy']], expected['capacity'])
        compact = [[r[k] for k in ('id','slot','start','finish','wait','turnaround')] for r in rows]
        if compact != expected['rows']:
            raise AssertionError(f"Mismatch: {expected['policy']}, {expected['capacity']} slots")
        checked += len(rows)
        print(f"PASS {expected['policy']}: {expected['capacity']} slots, {len(rows):,} flights")
    print(f'PASS: {checked:,} scheduled flight records match the original JavaScript.')
