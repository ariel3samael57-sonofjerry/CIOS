## Timestep Scheduler

Basic scheduler uses dimensional time units for AI lang steps.
Define unit as struct with value and dimension tag.
Advance applies delta scaled by unit factor.
No libc, pure freestanding C11 compatible.
Fallback chain preserved for model calls.
Matrix gap report remains separate concern.
Change limited to one new file only.
