"""
MaxMin Scheduler
Assigns each task to the VM with the maximum expected completion time.
Used to balance load across heterogeneous VMs.
No energy awareness. No consolidation.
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


class MaxMinScheduler:
    """
    MaxMin — for each task, pick the VM that maximises
    expected execution time. Tends to spread load to slower VMs
    freeing faster VMs for other tasks.
    No energy awareness. No consolidation.
    """

    def __init__(self, vm_pool):
        self.vms = vm_pool
        self.epoch_count = 0

    def run_epoch(self, epoch: int, sim_time: float, tasks: list) -> EpochMetrics:
        m = EpochMetrics(epoch=epoch, tasks_arrived=len(tasks))

        for task in tasks:
            # Find VM with maximum execution time (slowest VM)
            best_vm = None
            best_time = -1.0
            for vm in self.vms:
                if vm.mips > 0 and vm.current_load < 0.95:
                    exec_time = task.mi / vm.mips
                    if exec_time > best_time:
                        best_time = exec_time
                        best_vm = vm

            if best_vm is None:
                # Fallback to any VM
                for vm in self.vms:
                    if vm.current_load < 0.99:
                        best_vm = vm
                        best_time = task.mi / vm.mips if vm.mips > 0 else 9999
                        break

            if best_vm is None:
                m.tasks_violated += 1
                continue

            best_vm.current_load = min(1.0, best_vm.current_load + 0.05)
            deadline_window = max(1, task.deadline - sim_time)
            if best_time > deadline_window:
                m.tasks_violated += 1
            else:
                m.tasks_completed += 1

        # Energy — MaxMin keeps ALL VMs running
        total_energy = 0.0
        for vm in self.vms:
            p = vm.power_idle_w + (vm.power_full_w - vm.power_idle_w) * vm.current_load
            total_energy += p * 120 / 3600 / 1000
            vm.current_load = max(0.0, vm.current_load - 0.08)

        m.energy_kwh = total_energy
        m.vms_active = len(self.vms)
        self.epoch_count += 1
        return m