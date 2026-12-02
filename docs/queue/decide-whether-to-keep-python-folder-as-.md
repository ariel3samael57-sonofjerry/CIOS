# Decide Whether To Keep Python Folder As 

<!-- drafted by the CIOS dev queue (job #671, model tier large); merged on green CI, reported -->
## Python Folder Strategy for CIOS

The Python folder should stay as a STEM library collection. Kernel sources remain limited to freestanding C11 files under kernel/. Components such as kernel/sched.c, kernel/vmm.c, kernel/shell.c, and kernel/evolve.c handle scheduling, memory, command processing, and self-development without external language layers. Python and shell tools function only for bootstrap steps before the C kernel takes over. Developing a CIOS-style Python language would shift effort away from preferred areas including AI lang and SEAL. The additive-only drive rule and t3.micro load guard both favor minimal additions that compile directly with existing toolchains. Keeping the folder as a static collection preserves focus on verified modules like kernel/virtio_blk.c and kernel/net.c. This path supports testnet-only validation while avoiding any expansion that could trigger toolchain or timeout issues during CI runs.
