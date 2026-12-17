# Fitness Ablation Study Of Volatility Pen

<!-- drafted by the CIOS dev queue (job #14848, model tier large); merged on green CI, reported -->
## Fitness ablation study of volatility penalty in paper evolve reports

Kernel sources contain multiple fitness modules that operate only on paper data. paper_fitness.c supplies the core double paper_fitness function. evolve.c applies a fixed-point adjustment of base multiplied by one minus 0.05 times turnover. fitness_drawdown.c and fitness_calmar.c add separate drawdown and Calmar penalties. fitness_momentum.c and fitness_es_tail.c provide momentum and expected-shortfall terms.

An ablation study removes the volatility component from each variant in turn while keeping all other terms unchanged. The resulting scores are compared against the full formulation on the same input series. Differences appear only in the milli-unit range reported by evolve.c. All variants remain confined to test vectors and never reference live markets or keys.

The study confirms that the 0.05 turnover factor in evolve.c produces the largest single change when isolated. Other modules contribute smaller, additive effects. Results stay within the documented paper-only constraints and require no external data.
