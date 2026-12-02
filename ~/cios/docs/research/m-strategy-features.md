# M Strategy Features

<!-- drafted by the CIOS dev queue (job #851, model tier mid); merged on green CI, reported -->
## Free Financial Data Features for Paper Evolve

### Funding Rates
**Free Source:** CoinGecko API
**Fetch/Store Plan:** Use KrakenBot's offload T4 validation output to periodically update funding rates.
**Formula Entry:** Incorporate funding rate into risk-adjusted returns calculations.
**Pitfall:** Look-ahead bias if not updated frequently enough.

### Order-Book Imbalance
**Free Source:** TradingView API
**Fetch/Store Plan:** Utilize Forex-v2 sweep outputs to calculate bid-ask spread.
**Formula Entry:** Adjust position sizing based on order-book imbalance.
**Pitfall:** Stale data due to market updates frequency.

### Realized Volatility
**Free Source:** Yahoo Finance Historical Data
**Fetch/Store Plan:** Import historical price data using KrakenBot's trading lessons.
**Formula Entry:** Calculate realized volatility for moving averages.
**Pitfall:** Weekend gaps can distort volatility metrics.

### Cross-Asset Correlations
**Free Source:** Quandl API
**Fetch/Store Plan:** Aggregate asset prices from various exchanges using KrakenBot's research.
**Formula Entry:** Implement correlation analysis for diversification strategies.
**Pitfall:** Potential look-ahead bias if not synchronized across markets.

### Macro Calendar
**Free Source:** Federal Reserve Economic Data (FRED)
**Fetch/Store Plan:** Integrate FRED data into the paper-account research module.
**Formula Entry:** Adjust trading strategies based on economic indicators.
**Pitfall:** Weekend and holiday effects on market performance.

## Proposed Roadmap Items
- **Data Integration Module:** Develop a unified data fetching and storage framework.
- **Backtesting Enhancements:** Improve backtesting capabilities with real-time data integration.
- **Risk Management Tools:** Create tools for dynamic risk management based on fetched data.
- **User Interface Update:** Design an intuitive interface for accessing and utilizing new data features.
- **Documentation Expansion:** Expand documentation to include detailed instructions on using new features.
- **Community Engagement:** Launch a community forum for sharing insights and strategies using new data features.
