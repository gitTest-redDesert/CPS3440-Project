from .fcfs import fcfs
from .sjf import sjf
from .priority import priority_scheduling

POLICIES = {'FCFS': fcfs, 'SJF': sjf, 'Priority': priority_scheduling}
