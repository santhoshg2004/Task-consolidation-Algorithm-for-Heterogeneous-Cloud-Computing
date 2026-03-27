"""
Baselines package — classical scheduling algorithms for comparison.

Schedulers:
    - RoundRobinScheduler  : circular assignment, no energy awareness
    - FCFSScheduler        : first come first served
    - MinMinScheduler      : assign to VM with minimum execution time
    - MaxMinScheduler      : assign to VM with maximum execution time

All baselines expose the same interface as PMECXScheduler:
    scheduler.run_epoch(epoch, sim_time, tasks) -> EpochMetrics

This makes fair comparison trivial — swap the scheduler object,
run the same workload, compare results.
"""

from .roundrobin import RoundRobinScheduler
from .fcfs import FCFSScheduler
from .minmin import MinMinScheduler
from .maxmin import MaxMinScheduler

__all__ = [
    "RoundRobinScheduler",
    "FCFSScheduler",
    "MinMinScheduler",
    "MaxMinScheduler",
]