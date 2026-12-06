# Draft Gap Report For Simulation Timestep

<!-- drafted by the CIOS dev queue (job #2324, model tier large); merged on green CI, reported -->
## Draft gap report for simulation timestep precision in Skynet

Filed by resistor network solver app. This report identifies precision shortfalls in timestep handling within Skynet simulation paths. Current kernel components such as monte_carlo.c and paper_backtest.c advance fixed intervals without sub-step correction or drift compensation. Evolve.c and paper_evolve_fitness.c record outcomes at coarse granularity that masks accumulation errors across repeated runs. Walkforward_anchor.c anchors dates yet omits fractional timestep scaling required for resistor network solvers. 

Observed gaps include absence of adaptive delta tracking, lack of cross-validation against higher-resolution references, and no portable hooks for external timestep sources. These limit reliability on testnet or paper configurations only. Recommended next steps center on additive updates to observe.c ring buffers and policy.c evaluation loops to expose precision controls. All work remains confined to documented kernel sources and avoids any live execution paths. Total word count supports focused review before further refinement.
