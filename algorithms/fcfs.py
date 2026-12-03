"""First Come First Served (FIFO): earliest ready flight goes first."""
from collections import deque
from .common import simulate


class FCFSQueue:
    def __init__(self):
        self.jobs = deque()

    def push(self, job):
        self.jobs.append(job)

    def pop(self):
        return self.jobs.popleft()

    def __bool__(self):
        return bool(self.jobs)


def fcfs(jobs, capacity=4):
    return simulate(jobs, capacity, FCFSQueue())
