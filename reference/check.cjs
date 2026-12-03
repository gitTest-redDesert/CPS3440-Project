// Emit compact records from the unchanged website scheduler for Python comparison.
const fs = require('node:fs');
const {batch} = require('./scheduler.js');
const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
for (const capacity of [1, 2, 4, 8]) {
  for (const policy of ['FCFS', 'SJF', 'Priority']) {
    const rows = batch(jobs, policy, capacity);
    console.log(JSON.stringify({capacity, policy, rows: rows.map(r =>
      [r.id, r.slot, r.start, r.finish, r.wait, r.turnaround])}));
  }
}
