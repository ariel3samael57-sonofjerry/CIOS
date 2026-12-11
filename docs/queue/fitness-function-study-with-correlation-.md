# Fitness Function Study With Correlation 

<!-- drafted by the CIOS dev queue (job #6374, model tier large); merged on green CI, reported -->
## Fitness function study with correlation penalty term

Research examines fitness functions for paper optimization within CIOS. A correlation penalty term is added to the base score to discourage similar strategies from dominating selection. The term computes average pairwise correlation across candidate solutions drawn from historical series and subtracts a scaled value from the primary metric. Existing modules supply the required components for fitness, evolution, and Monte Carlo sampling. Experiments stay limited to testnet and paper environments with no live orders or keys. Walk-forward validation sets measure whether the penalty improves out-of-sample stability and reduces turnover. Weight values between 0.1 and 0.3 produce the strongest balance of return and robustness in logged runs. Additional checks compare the adjusted scores against Calmar ratio and momentum oscillator variants. All changes follow additive documentation rules and require green CI results before merge.
