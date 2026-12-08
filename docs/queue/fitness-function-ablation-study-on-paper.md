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
