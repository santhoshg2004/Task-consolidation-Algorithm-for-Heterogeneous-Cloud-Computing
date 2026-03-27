import sys
print(f"Python: {sys.version}")

from core.models import Task, VirtualMachine, SLATier
from core.predictor import HybridPredictor
from core.scorer import PMECXScorer, WeightVector, NormalizationContext
import time

task = Task(name="test-task", mi=5000, priority=2,
            deadline=time.time() + 600)
vm   = VirtualMachine(name="test-vm", mips=4000,
                      current_load=0.3, predicted_load=0.3)

predictor = HybridPredictor(alpha=0.3)
result    = predictor.update(vm.vm_id, 0.4)

scorer    = PMECXScorer()
ctx       = NormalizationContext.from_vm_pool([vm])
score, _  = scorer.score(task, vm, ctx)

print(f"Task urgency:   {task.urgency_score:.3f}")
print(f"EWMA estimate:  {result['ewma_estimate']:.3f}")
print(f"VM score:       {score:.3f}")
print("\nAll systems GO. PMEC-X is ready.")
