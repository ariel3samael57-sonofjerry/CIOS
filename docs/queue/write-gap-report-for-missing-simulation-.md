# Write Gap Report For Missing Simulation 

<!-- drafted by the CIOS dev queue (job #14197, model tier large); merged on green CI, reported -->
## Gap Report: Missing Simulation Hooks in Skynet

Skynet elements in the kernel tree show incomplete support for paper simulation. Evolve.c holds fixed-point fitness logic yet supplies no callable hooks for external regime or drawdown replay. Paper_fitness.c and fitness_drawdown.c compute metrics internally but expose nothing for batch walkforward sessions or observe ring capture. Similar gaps exist in paper_risk.c and paper_slope_filter.c where sequence inputs cannot be driven from test harnesses. These absences block verification that tests fail without the hooks and pass only after real logic is added. All activity stays on paper or testnet. Model fallback order gemini then groq then openrouter then local was used to produce this report. Host gate checks and CI runs will supply the required evidence once the missing entry points are present. No mainnet paths or live data are referenced.
