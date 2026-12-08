## Forex Go-Live Runbook

Paper trading only. Start with simulated 100 USD balance. No real funds or live orders permitted. Verify broker testnet connectivity and API keys in isolated environment before any execution.

Scale rules: Increase position size by 10 percent only after three consecutive profitable sessions with drawdown below 2 percent. Cap total exposure at 50 percent of current balance. Reduce size by 50 percent on any single loss exceeding 1 percent.

Kill switch: Monitor equity curve every 15 minutes. Trigger immediate halt if daily loss reaches 5 percent or any trade violates risk limit. Log all events to immutable store and notify via predefined channel. Resume only after manual review and reset of parameters.

All operations remain on testnet. Record every decision with timestamp and rationale. Review weekly for rule adherence.
