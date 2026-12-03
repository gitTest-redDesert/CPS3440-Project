"""Highest recorded departure-delay priority first; no preemption or aging."""
import heapq
from .common import simulate


class PriorityQueue:
    def __init__(self):
        self.jobs = []

    def push(self, job):
        # Negation makes Python's min-heap select the largest priority.
        key = (-job['priority'], job['ready'], job['id'], job)
        heapq.heappush(self.jobs, key)

    def pop(self):
        return heapq.heappop(self.jobs)[-1]

    def __bool__(self):
        return bool(self.jobs)


def priority_scheduling(jobs, capacity=4):
    return simulate(jobs, capacity, PriorityQueue())
