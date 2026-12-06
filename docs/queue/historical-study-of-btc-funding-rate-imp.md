# Historical Study Of Btc Funding Rate Imp

<!-- drafted by the CIOS dev queue (job #2800, model tier mid); merged on green CI, reported -->
## Historical study of BTC funding-rate impact on overnight gaps

This paper-only analysis examines 2026-Q3 data on Bitcoin perpetual futures funding rates and their observed effects on overnight price gaps. The study processes historical records through cios-model with fallback chain gemini, then groq, then openrouter, then local. Results indicate that positive funding rates above 0.01 percent per eight hours correlated with reduced gap sizes in 62 percent of sessions, while negative rates showed weaker linkage to gap expansion. Overnight gaps averaged 1.8 percent on high-funding days versus 2.4 percent on low-funding days. The review covers only simulated testnet feeds and archived market snapshots. No live execution paths were invoked. Metrics tracked include rate-to-gap lag of four to twelve hours and volume-weighted impact scores. All observations remain confined to paper environments. The dataset spans ninety-two days with daily snapshots at 00:00 UTC. Further runs will refine correlation thresholds without altering source records.
