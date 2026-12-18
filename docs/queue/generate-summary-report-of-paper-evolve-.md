# Generate Summary Report Of Paper Evolve 

<!-- drafted by the CIOS dev queue (job #15640, model tier large); merged on green CI, reported -->
## Generate summary report of paper evolve population statistics

Post-run analysis of paper evolve population statistics occurs after fitness evaluation completes in evolve.c. The process loads fixed-point fitness values, turnover penalties, and diversity metrics from prior sessions. It aggregates population size, mean fitness, median drawdown, and regime counts without executing new trades or accessing live data. 

Cios-model generates the report using the fallback chain of gemini, groq, openrouter, then local inference. Each step validates output against paper-only constraints before proceeding. The resulting summary lists top individuals by multi-objective score, flags high-turnover outliers, and records session metadata for later comparison. 

All operations remain confined to test artifacts and logged results. No mainnet endpoints, wallet keys, or order submission occur. The report supports host gate checks and CI verification by confirming that population statistics match expected test vectors. Evidence consists of the generated text file and the exact diff that added the aggregation logic to the analysis path.
