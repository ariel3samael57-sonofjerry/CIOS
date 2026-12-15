# Paper Study Of Volume Spike Impact On Su

<!-- drafted by the CIOS dev queue (job #12955, model tier large); merged on green CI, reported -->
## Paper study of volume spike impact on subsequent returns

This paper study examines how abrupt volume increases affect returns in the periods that follow. The work stays within historical data and testnet environments. It draws on existing CIOS components for backtesting, fitness evaluation, and regime detection to measure post-spike behavior across multiple sessions.

Volume spikes are identified by comparing current turnover against a rolling baseline. Subsequent returns are tracked over fixed forward windows while controlling for volatility and correlation. Metrics include profit factor, maximum drawdown, and tail-risk estimates. All calculations remain paper-only and use fixed-point arithmetic to avoid floating-point drift.

The study applies walk-forward expansion and batch validation to guard against overfitting. Diversity penalties and momentum oscillators help isolate genuine volume effects from noise. Results are logged through the journal and verified by supply and target checks before acceptance.

Fallback model routing ensures consistent output when primary inference paths are unavailable. Every step requires failing tests to pass only after the logic change, followed by host gate review and green CI status. Evidence consists of test logs and the exact diff that introduced the measured behavior. The approach produces reproducible observations limited to documented datasets.
