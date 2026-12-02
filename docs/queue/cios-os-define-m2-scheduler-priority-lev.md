# Cios Os Define M2 Scheduler Priority Lev

<!-- drafted by the CIOS dev queue (job #795, model tier tiny); merged on green CI, reported -->
## CIOS OS: Define M2 scheduler priority levels spec

The M2 scheduler defines ten priority levels for tasks under SMP operation. Level zero is reserved for the idle thread. Levels one and two handle background maintenance. Levels three through five cover standard user processes. Levels six and seven support interactive workloads. Levels eight and nine manage time critical kernel services. Level ten is for non preemptible real time handlers. Preemption rules require an immediate context switch when a ready task holds a strictly higher priority than the current one. The scheduler evaluates priorities on every timer interrupt and after any wake up event. A running task at a given level yields only to higher levels and never to equal or lower ones. Affinity masks may restrict task placement across cores but do not alter priority ordering. All scheduling decisions stay within the test environment constraints. The implementation draws from existing process structures to maintain compatibility.
