# Evolve Search Space Add Paperpolicy Exit

<!-- drafted by the CIOS dev queue (job #1928, model tier large); merged on green CI, reported -->
## Design for Evolve Search Space Extension

The evolve module in the CIOS kernel expands its gene set to treat PaperPolicy exit parameters as first-class genes. These parameters originate in the policy subsystem and now participate directly in mutation, crossover, and fitness scoring. The mapping occurs at the interface between evolve.c and policy.c so that exit thresholds become selectable traits during population generation.

A breakeven-stop hole augments the existing termination logic. When cumulative fitness gains fall below a computed breakeven threshold for a configurable number of generations, the search halts without further evaluation. This hole integrates with the scheduler's high-score tracking and the test-vector milestone system to avoid wasted cycles on plateaus.

The design keeps all modifications additive. No existing gene encodings or stop conditions are removed. The change respects the documented preference for minimal, recountable updates that apply cleanly under version control. Resulting search runs remain compatible with the current freestanding C11 kernel build and the portable shell layer.
