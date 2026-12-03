"""Non-preemptive SJF: shortest service among flights that are ready."""
import heapq
from .common import simulate


class SJFQueue:
    def __init__(self):
        self.jobs = []

    def push(self, job):
        key = (job['service'], job['ready'], job['id'], job)
        heapq.heappush(self.jobs, key)

    def pop(self):
        return heapq.heappop(self.jobs)[-1]

    def __bool__(self):
        return bool(self.jobs)


def sjf(jobs, capacity=4):
    return simulate(jobs, capacity, SJFQueue())
