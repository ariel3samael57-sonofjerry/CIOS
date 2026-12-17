# Generate Paper Report On 2026 Volatility

<!-- drafted by the CIOS dev queue (job #14942, model tier large); merged on green CI, reported -->
## Generate paper report on 2026 volatility regime transitions

Historical analysis of 2026 volatility regime transitions relies exclusively on paper and testnet data sets. The workflow invokes cios-model through a fallback chain of gemini, then groq, then openrouter, then local execution. Each step processes regime indicators such as ADX slope, Hurst exponent, and momentum oscillators drawn from archived walk-forward sessions. Output remains limited to summary statistics that record transition frequency, average duration, and associated drawdown metrics without any live execution paths. 

Validation requires the target file to contain executable logic that produces measurable results. Tests must demonstrate failure prior to the update and pass afterward, with host gate checks and CI status both green. Evidence consists of captured test logs plus the precise diff that introduced the functional change. All activity stays within documented paper constraints and avoids any reference to external accounts or production environments.
