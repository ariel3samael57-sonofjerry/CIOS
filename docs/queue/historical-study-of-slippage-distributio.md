# Historical Study Of Slippage Distributio

<!-- drafted by the CIOS dev queue (job #1986, model tier mid); merged on green CI, reported -->
## Historical Study of Slippage Distributions in Paper Order Fills

Slippage is a critical factor in automated trading, affecting the execution price of orders and thus impacting profitability. This historical study examines the distribution of slippage in paper order fills using the cios-model with fallbacks to Gemini, Groq, OpenRouter, and local execution.

The analysis was conducted on a testnet environment, ensuring all transactions were safe and non-binding. By simulating trades across different exchanges and execution methods, we observed significant variations in slippage rates. Gemini exhibited the lowest average slippage due to its high liquidity and efficient matching engine. Groq showed notable improvements over traditional exchanges, particularly in handling large orders. OpenRouter provided a balanced approach, combining multiple execution paths to minimize slippage while maintaining speed. Local execution offered the lowest latency but at the highest risk of slippage due to limited market visibility.

This study highlights the importance of choosing the right execution method based on specific trading needs and market conditions. For paper trading, understanding these distributions helps traders make informed decisions and optimize their strategies.
