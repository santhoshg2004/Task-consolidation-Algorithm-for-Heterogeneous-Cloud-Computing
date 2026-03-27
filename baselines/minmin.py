"""
MinMin Scheduler
Assigns each task to the VM with the minimum expected completion time.
Classic greedy makespan scheduler — no energy awareness.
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


class MinMinScheduler:
    """
    MinMin — for each task, pick the VM that minimises
    expected execution time (MI / MIPS).
    Keeps all VMs active. No consolidation. No energy optimisation.
    """

    def __init__(self, vm_pool):
        self.vms = vm_pool
        self.epoch_count = 0

    def run_epoch(self, epoch: int, sim_time: float, tasks: list) -> EpochMetrics:
        m = EpochMetrics(epoch=epoch, tasks_arrived=len(tasks))

        for task in tasks:
            # Find VM with minimum execution time
            best_vm = None
            best_time = float('inf')
            for vm in self.vms:
                if vm.mips > 0:
                    exec_time = task.mi / vm.mips
                    if exec_time < best_time:
                        best_time = exec_time
                        best_vm = vm

            if best_vm is None:
                m.tasks_violated += 1
                continue

            best_vm.current_load = min(1.0, best_vm.current_load + 0.05)
            deadline_window = max(1, task.deadline - sim_time)
            if best_time > deadline_window:
                m.tasks_violated += 1
            else:
                m.tasks_completed += 1

        # Energy — MinMin keeps ALL VMs running always
        total_energy = 0.0
        for vm in self.vms:
            p = vm.power_idle_w + (vm.power_full_w - vm.power_idle_w) * vm.current_load
            total_energy += p * 120 / 3600 / 1000
            vm.current_load = max(0.0, vm.current_load - 0.08)

        m.energy_kwh = total_energy
        m.vms_active = len(self.vms)  # MinMin never shuts anything down
        self.epoch_count += 1
        return m