# Document Numerics Gap Report From Pid Ap

<!-- drafted by the CIOS dev queue (job #13438, model tier large); merged on green CI, reported -->
## Document numerics gap report from PID app

Analysis of the PID application within kernel/proc.c identifies numeric handling shortfalls in process tracking and resource accounting. The 434-line module lacks fixed-point precision for metrics such as priority scaling and memory allocation counters, leading to potential drift in long-running sessions. Cross-reference with kernel/evolve.c shows that fitness calculations already employ milli-unit fixed-point arithmetic, yet no equivalent path exists for PID state updates. Kernel/slab.c and kernel/heap.c provide allocation primitives but omit overflow guards on 64-bit counters used by PID dispatch. 

The gap affects engineering research closure because test vectors in kernel/test_walkforward.c pass only under idealized integer inputs. Paper or testnet execution remains the sole permitted mode. Recommended remediation requires real logic insertion into proc.c for bounded numeric conversion, verified by failing tests that succeed post-change. Host gate checks and CI must report green status with accompanying test output and unified diff evidence. Fallback model chain of gemini, groq, openrouter, then local ensures consistent numerics review without local inference load. This produces a minimal, additive document update limited to observed source facts.
