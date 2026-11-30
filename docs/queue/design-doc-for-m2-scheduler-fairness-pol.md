# Design Doc For M2 Scheduler Fairness Pol

<!-- drafted by the CIOS dev queue (job #706, model tier mid); merged on green CI, reported -->
## Design Doc for M2 Scheduler Fairness Policy

The M2 scheduler in CIOS supports two primary fairness policies: priority-based scheduling and round-robin scheduling. These policies can be configured through a set of parameters that influence how tasks are executed.

### Priority-Based Scheduling

In priority-based scheduling, tasks are assigned a priority level, and the scheduler executes them based on their priority. Higher-priority tasks receive more CPU time than lower-priority tasks. This policy is useful in scenarios where certain tasks require immediate execution.

#### Configuration Parameters:
- `max_priority`: Maximum priority level for tasks.
- `min_priority`: Minimum priority level for tasks.
- `default_priority`: Default priority level for new tasks.

### Round-Robin Scheduling

Round-robin scheduling assigns equal CPU time slices to each task in a cyclic manner. This ensures that no single task monopolizes the CPU, promoting fairness among all tasks.

#### Configuration Parameters:
- `time_slice`: Duration of CPU time slice allocated to each task.
- `quantum_factor`: Multiplier for adjusting the time slice duration dynamically.

### Metrics for Evaluation

To evaluate the effectiveness of the scheduler, several metrics are collected:

- **CPU Utilization**: Percentage of CPU time used by tasks.
- **Task Completion Time**: Average time taken for tasks to complete.
- **Response Time**: Average time taken for tasks to respond to events.
- **Throughput**: Number of tasks completed per unit time.

These metrics help in tuning the scheduler parameters to achieve optimal performance and fairness.

### Conclusion

The M2 scheduler in CIOS provides flexibility in choosing between priority-based and round-robin scheduling policies. By configuring appropriate parameters and monitoring key metrics, users can ensure efficient and fair task execution in their applications.
