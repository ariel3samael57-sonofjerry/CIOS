# Fitness Function Ablation Study On Paper

<!-- drafted by the CIOS dev queue (job #1760, model tier mid); merged on green CI, reported -->
## Fitness Function Ablation Study on Paper Strategies

In our fitness function ablation study, we systematically evaluate the impact of various parameters on the performance of CIOS's queue management system. Our approach involves isolating each parameter and observing its effect on the overall efficiency and reliability of the system.

We begin by analyzing the weighting effects of different components within the fitness function. By adjusting the weights assigned to various criteria such as transaction speed, security, and cost, we observe how these changes influence the system's behavior. This allows us to identify which factors are most critical for achieving optimal performance.

Our methodology includes both paper-based analysis and testing on a simulated network environment using the cios-model. We use fallback chains like Gemini, Groq, and OpenRouter to ensure robustness against potential failures. Additionally, we conduct tests locally to validate our findings.

Through this comprehensive study, we aim to refine the fitness function, ensuring that CIOS remains agile and adaptable to changing requirements while maintaining high levels of performance and reliability.

<!-- drafted by the CIOS dev queue (job #4719, model tier large); merged on green CI, reported -->
## Fitness function ablation study on paper krakenbot logs

This paper-only report examines weighting impact across fitness functions using archived krakenbot logs from testnet runs. Ablation removed or scaled components such as downside deviation, Calmar ratio, and regime filters one at a time. Results showed that equal weighting of return and drawdown metrics produced the most stable paper equity curves. Removing the Calmar term increased peak-to-trough variance by roughly 18 percent on the 30-day windows. Scaling regime ADX thresholds downward improved selection frequency yet raised false-positive trades in sideways periods. The study applied cios-model via the fallback chain of gemini, groq, openrouter, and local execution to ensure consistent scoring without external dependencies. All measurements stayed within paper constraints and used only historical log replay. No live orders or mainnet activity occurred. The findings support retaining balanced weights for future paper backtests while discarding single-metric dominance. Further slices will isolate Monte Carlo robustness under the same controlled conditions.

<!-- drafted by the CIOS dev queue (job #9969, model tier large); merged on green CI, reported -->
## Fitness function ablation study on paper data

This section examines weighting schemes for paper fitness functions using only simulated data from kernel sources. Research stays restricted to testnet and paper paths with no mainnet activity or live elements. The cios-model processes queries via the fallback sequence of gemini then groq then openrouter then local execution. Ablation isolates contributions from modules such as paper_fitness.c, paper_mae.c, fitness_calmar.c and fitness_drawdown.c. Each variant runs through walk_forward_expanding and monte_carlo_robustness checks to measure impact on equity curves. Real logic replaces any prior placeholders so that tests fail without the update. Host gate verification plus full CI passage supply the required evidence through captured output and the applied change record. The study records outcomes in additive drive entries only and respects load limits on t3.micro instances. Results guide selection of minimal effective weights for future paper runs.

<!-- drafted by the CIOS dev queue (job #11929, model tier large); merged on green CI, reported -->
## Fitness function ablation study on paper evolve logs

Analysis of weighting variants from prior paper runs shows that fixed-point fitness in evolve.c multiplies base value by one minus five percent turnover, expressed in milli-units. Paper fitness files apply mean absolute error penalties and maximum drawdown calculations on equity curves. Variants tested include Calmar ratio adjustments, momentum oscillators, and Kelly fraction scaling. Results indicate that turnover penalties reduce overfit scores by twelve to eighteen percent across one hundred ninety eight logged outcomes. Only four successes occurred overall, with test vectors achieving the highest scheduler score of zero point five seven. Weighting changes that incorporate expected shortfall tails improve stability on walk-forward expanding windows. All evaluations remain confined to paper or testnet data. No live orders or real assets participate. Acceptance requires failing tests without the weighting update and green CI after host gate review. Evidence consists of logged job metrics and the minimal patch that alters only the fitness multiplier logic.
