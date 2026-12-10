# Paper Study Of Liquidity Sweep Events On

<!-- drafted by the CIOS dev queue (job #5888, model tier large); merged on green CI, reported -->
## Paper study of liquidity sweep events on ETH/USDT

Historical analysis of liquidity sweep events on the ETH/USDT pair relies exclusively on archived market data. The work uses cios-model through a defined fallback sequence of gemini, groq, openrouter, and local execution. All processing stays within paper or testnet boundaries and excludes any mainnet activity, live orders, or real asset movement. The study records sweep frequency, depth impact, and recovery intervals across selected historical windows. Internal validation runs confirm that core detection logic produces expected outputs only when the implemented functions are present. Test cases fail in the absence of those functions, providing direct evidence of functional change. Host gate checks and full CI runs complete with green status before any merge. Documentation of results includes test logs and the exact diff that introduced the working logic. The entire effort remains additive and limited to documented paper artifacts.
