# Draft Numerics Rigor Gap Report From Sim

<!-- drafted by the CIOS dev queue (job #11872, model tier large); merged on green CI, reported -->
## Draft numerics rigor gap report from simulation example

Simulation sources expose clear gaps in numerics rigor. Kernel files including cios_monte_carlo.c, fitness_drawdown.c, paper_mae.c, paper_fitness.c, and evolve.c contain basic statistical and fitness routines limited to paper or testnet use. These routines apply double or fixed-point arithmetic yet omit documented bounds checks, overflow handling, and full edge-case coverage across all execution paths. Parameter sensitivity and regime-shift tests remain absent from walkforward and monte_carlo helpers. Gap closure demands insertion of real logic that causes existing tests to fail without the change. Only host gate plus green CI counts as acceptance. All activity stays paper or testnet only. Generation follows the cios-model fallback chain of gemini then groq then openrouter then local. Evidence consists solely of test output paired with the minimal diff.
