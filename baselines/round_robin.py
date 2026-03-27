"""
Round Robin Scheduler
Assigns tasks to VMs in circular order regardless of load or energy.
Most common real-world default scheduler.
"""
from dataclasses import dataclass


@dataclass
class EpochMetrics:
    epoch: int
    tasks_arrived: int = 0
    tasks_completed: int = 0
    tasks_violated: int = 0
    energy_kwh: float = 0.0
    vms_active: int = 0
    regime_changes: int = 0


class RoundRobinScheduler:
    """
    Round Robin — assigns tasks to VMs in circular order.
    No awareness of load, energy, deadlines, or carbon.
    Keeps all VMs running all the time.
    Most common production scheduler — our primary baseline.
    """

    def __init__(self, vm_pool):
        self.vms = vm_pool
        self.pointer = 0       # current position in round robin
        self.epoch_count = 0

    def run_epoch(self, epoch: int, sim_time: float, tasks: list) -> EpochMetrics:
        m = EpochMetrics(epoch=epoch, tasks_arrived=len(tasks))
        n = len(self.vms)

        for task in tasks:
            vm = self.vms[self.pointer % n]
            self.pointer += 1

            vm.current_load = min(1.0, vm.current_load + 0.05)
            exec_time = task.mi / vm.mips if vm.mips > 0 else 9999
            deadline_window = max(1, task.deadline - sim_time)

            if exec_time > deadline_window:
                m.tasks_violated += 1
            else:
                m.tasks_completed += 1

        # Energy — Round Robin keeps ALL VMs running at all times
        total_energy = 0.0
        for vm in self.vms:
            p = vm.power_idle_w + (vm.power_full_w - vm.power_idle_w) * vm.current_load
            total_energy += p * 120 / 3600 / 1000
            vm.current_load = max(0.0, vm.current_load - 0.08)

        m.energy_kwh = total_energy
        m.vms_active = len(self.vms)  # Round Robin never shuts anything down
        self.epoch_count += 1
        return m