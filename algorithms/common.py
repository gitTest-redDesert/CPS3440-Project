"""Shared event loop for independent airport-day queues."""
import heapq
import math


def validate(jobs, capacity):
    if type(capacity) is not int or not 1 <= capacity <= 32:
        raise ValueError('Capacity must be an integer from 1 to 32')
    ids = set()
    for job in jobs:
        if not isinstance(job, dict):
            raise ValueError('Each flight must be a dictionary')
        flight_id = job.get('id')
        if type(flight_id) is not int or flight_id in ids:
            raise ValueError('Flight IDs must be unique integers')
        ids.add(flight_id)
        for field in ('ready', 'service', 'priority'):
            value = job.get(field)
            if type(value) not in (int, float) or not math.isfinite(value):
                raise ValueError(f'{field} must be a finite number')
        if job['service'] <= 0 or job['priority'] < 0:
            raise ValueError('Service must be positive and priority nonnegative')


def simulate(jobs, capacity, waiting):
    """Run one scenario. A waiting queue supplies the policy's push/pop rules."""
    jobs = list(jobs)
    validate(jobs, capacity)
    jobs = sorted(jobs, key=lambda job: (job['ready'], job['id']))
    if not jobs:
        return []
    free = list(range(capacity))  # A min-heap chooses the lowest free slot ID.
    busy = []
    result = []
    index = 0
    time = jobs[0]['ready']
    while len(result) < len(jobs):
        while busy and busy[0][0] <= time:
            _, slot = heapq.heappop(busy)
            heapq.heappush(free, slot)
        while index < len(jobs) and jobs[index]['ready'] <= time:
            waiting.push(jobs[index])
            index += 1
        while free and waiting:
            job = waiting.pop()
            slot = heapq.heappop(free)
            finish = time + job['service']
            result.append(dict(job, slot=slot, start=time, finish=finish,
                               wait=time-job['ready'], turnaround=finish-job['ready']))
            heapq.heappush(busy, (finish, slot))
        if len(result) == len(jobs):
            break
        next_arrival = jobs[index]['ready'] if index < len(jobs) else math.inf
        next_finish = busy[0][0] if busy else math.inf
        time = min(next_arrival, next_finish)
    return result


def group_flights(jobs):
    groups = {}
    for job in jobs:
        if not job.get('date') or not job.get('origin'):
            raise ValueError('Batch flights need date and origin')
        groups.setdefault((job['date'], job['origin']), []).append(job)
    return groups


def batch(jobs, algorithm, capacity=4):
    if type(capacity) is not int or not 1 <= capacity <= 32:
        raise ValueError('Capacity must be an integer from 1 to 32')
    result = []
    for scenario in group_flights(jobs).values():
        result.extend(algorithm(scenario, capacity))
    return result


def metrics(rows):
    """Throughput here is for ONE scenario; use summed spans for pooled results."""
    if not rows:
        return dict(count=0, meanWait=0, meanTurnaround=0, p95Wait=0,
                    maxWait=0, slowdown=0, throughput=0)
    waits = sorted(row['wait'] for row in rows)
    n = len(rows)
    span = max(row['finish'] for row in rows) - min(row['ready'] for row in rows)
    return dict(count=n, meanWait=sum(waits)/n,
                meanTurnaround=sum(row['turnaround'] for row in rows)/n,
                p95Wait=waits[math.ceil(n*.95)-1], maxWait=waits[-1],
                slowdown=sum(row['turnaround']/row['service'] for row in rows)/n,
                throughput=n/span*60)
