# Paper Study Of Liquidity Sweep Events On

<!-- drafted by the CIOS dev queue (job #5888, model tier large); merged on green CI, reported -->
## Paper study of liquidity sweep events on ETH/USDT

Historical analysis of liquidity sweep events on the ETH/USDT pair relies exclusively on archived market data. The work uses cios-model through a defined fallback sequence of gemini, groq, openrouter, and local execution. All processing stays within paper or testnet boundaries and excludes any mainnet activity, live orders, or real asset movement. The study records sweep frequency, depth impact, and recovery intervals across selected historical windows. Internal validation runs confirm that core detection logic produces expected outputs only when the implemented functions are present. Test cases fail in the absence of those functions, providing direct evidence of functional change. Host gate checks and full CI runs complete with green status before any merge. Documentation of results includes test logs and the exact diff that introduced the working logic. The entire effort remains additive and limited to documented paper artifacts.

<!-- drafted by the CIOS dev queue (job #14016, model tier large); merged on green CI, reported -->
## Paper study of liquidity sweep events on Kraken order book

Historical analysis of liquidity sweep events draws on Kraken order book replay data processed through CIOS paper modules. The study limits scope to testnet and archived records with no live execution paths. Kernel components such as paper_kraken.c, paper_slippage.c, paper_drawdown.c, and paper_position_manager.c supply the required metrics for sweep detection, slippage estimation, and regime classification. 

Cios-model runs first with the gemini endpoint, falls back to groq, then openrouter, and finally a local instance when remote services are unavailable. Each run records fitness values, drawdown statistics, and sweep frequency counts under fixed walk-forward windows. Output files remain in the drive layer for later review. 

Validation requires that host gate checks pass and that CI reports green status before any merge. Test cases exercise the full metric chain so that removal of the sweep logic causes immediate failure. All steps stay within paper constraints and avoid any reference to production keys or mainnet endpoints.
