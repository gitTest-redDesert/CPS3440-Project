import copy
import random
import unittest
from algorithms import POLICIES, fcfs, sjf, priority_scheduling
from algorithms.common import batch, metrics


def job(i, ready, service, priority=0, **extra):
    return dict(id=i, ready=ready, service=service, priority=priority, **extra)


def reference(jobs, policy, capacity):
    """Slow scan-based reference, deliberately without the production event loop."""
    pending = list(jobs)
    available = [float('-inf')] * capacity
    result = []
    time = min((j['ready'] for j in pending), default=0)
    while pending:
        slots = [i for i, finish in enumerate(available) if finish <= time]
        ready = [j for j in pending if j['ready'] <= time]
        if slots and ready:
            def key(j):
                first = j['service'] if policy == 'SJF' else -j['priority'] if policy == 'Priority' else 0
                return first, j['ready'], j['id']
            chosen = min(ready, key=key)
            slot = slots[0]
            finish = time + chosen['service']
            result.append(dict(chosen, slot=slot, start=time, finish=finish,
                               wait=time-chosen['ready'], turnaround=finish-chosen['ready']))
            available[slot] = finish
            pending.remove(chosen)
        else:
            time = min([j['ready'] for j in pending if j['ready'] > time] +
                       [finish for finish in available if finish > time])
    return result


class AlgorithmTests(unittest.TestCase):
    def test_known_orders_and_non_preemption(self):
        jobs = [job(1, 0, 6), job(2, 1, 4, 3), job(3, 2, 1, 10), job(4, 20, 2)]
        self.assertEqual([r['id'] for r in fcfs(jobs, 1)], [1, 2, 3, 4])
        self.assertEqual([r['id'] for r in sjf(jobs, 1)], [1, 3, 2, 4])
        self.assertEqual([r['id'] for r in priority_scheduling(jobs, 1)], [1, 3, 2, 4])
        self.assertEqual(fcfs(jobs, 1)[-1]['start'], 20)
        self.assertEqual(metrics(fcfs(jobs, 1))['meanWait'], 3.25)

    def test_priority_and_sjf_are_different(self):
        jobs = [job(1, 0, 8, 60), job(2, 0, 3, 0), job(3, 0, 5, 15)]
        self.assertEqual([r['id'] for r in sjf(jobs, 1)], [2, 3, 1])
        self.assertEqual([r['id'] for r in priority_scheduling(jobs, 1)], [1, 3, 2])

    def test_empty_ties_and_midnight(self):
        for algorithm in POLICIES.values():
            self.assertEqual(algorithm([]), [])
            rows = algorithm([job(3, -5, 2), job(1, -5, 2), job(2, -5, 2)], 2)
            self.assertEqual([(r['id'], r['start'], r['slot']) for r in rows],
                             [(1, -5, 0), (2, -5, 1), (3, -3, 0)])
            self.assertEqual(algorithm([job(1, 1500, 2)])[0]['start'], 1500)
        self.assertEqual(metrics([])['throughput'], 0)

    def test_simultaneous_arrival_and_completion(self):
        jobs = [job(1, 0, 5), job(2, 1, 9), job(3, 5, 1)]
        self.assertEqual([r['id'] for r in sjf(jobs, 1)], [1, 3, 2])

    def test_invalid_input(self):
        invalid = [[job(1, 0, 0)], [job(1, 0, -1)], [job(1, float('nan'), 1)],
                   [job(1, 0, 1, -1)], [job(1, 0, float('inf'))],
                   [job(1, 0, 1), job(1, 1, 1)], [job(True, 0, 1)], [{}]]
        for algorithm in POLICIES.values():
            for jobs in invalid:
                with self.assertRaises(ValueError):
                    algorithm(jobs)
            for capacity in (0, 33, -1, 1.5, True):
                with self.assertRaises(ValueError):
                    algorithm([], capacity)

    def test_input_is_unchanged(self):
        jobs = [job(2, 2, 3), job(1, 0, 4)]
        original = copy.deepcopy(jobs)
        for algorithm in POLICIES.values():
            algorithm(jobs)
        self.assertEqual(jobs, original)

    def test_airport_days_are_separate(self):
        jobs = [job(1, 0, 5, date='2024-01-01', origin='JFK'),
                job(2, 0, 5, date='2024-01-02', origin='JFK'),
                job(3, 0, 5, date='2024-01-01', origin='LGA')]
        for algorithm in POLICIES.values():
            self.assertEqual([r['start'] for r in batch(jobs, algorithm, 1)], [0, 0, 0])

    def test_metrics_by_hand(self):
        rows = fcfs([job(1, 0, 4), job(2, 0, 2)], 1)
        self.assertEqual(metrics(rows), dict(count=2, meanWait=2, meanTurnaround=5,
                                            p95Wait=4, maxWait=4, slowdown=2, throughput=20))

    def test_1200_random_reference_comparisons(self):
        rng = random.Random(3440)
        for trial in range(100):
            jobs = [job(i, rng.randrange(-10, 80), rng.randrange(1, 26), rng.randrange(60))
                    for i in range(40)]
            rng.shuffle(jobs)
            for capacity in (1, 2, 4, 8):
                for policy, algorithm in POLICIES.items():
                    with self.subTest(trial=trial, capacity=capacity, policy=policy):
                        rows = algorithm(jobs, capacity)
                        self.assertEqual(rows, reference(jobs, policy, capacity))
                        self.assertEqual(len({r['id'] for r in rows}), len(jobs))
                        for row in rows:
                            self.assertGreaterEqual(row['start'], row['ready'])
                            self.assertEqual(row['finish']-row['start'], row['service'])
                        for slot in range(capacity):
                            assigned = [r for r in rows if r['slot'] == slot]
                            for earlier, later in zip(assigned, assigned[1:]):
                                self.assertGreaterEqual(later['start'], earlier['finish'])


if __name__ == '__main__':
    unittest.main()
