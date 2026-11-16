"""CIOS financial arm (cios_finance).

This package merges three trading projects into one layout:

* Kraken Alpha 9-68 (13.0-reconstructed). It supplies the decision spine:
  alphas, ensemble, risk governor and the single execution authority.
* GlobalQuantSystem V1-V4. It supplies the Hurst/Fourier brain, fractional
  Kelly sizing, the cross-exchange gap finder, market-maker quotes, the
  FinBERT shield and the tax ledger.
* Project NeoCortex V3. It supplies the order-book whale imbalance, the
  Darwin RL network, the drawdown kill switch and the asset universe.

Paper / dry-run is the default. Nothing here sends an order unless the
configuration says ``mode: live`` and ``live_trading: true``, the
``FINANCE_LIVE_TRADING`` environment variable is ``true``, and a live
broker is passed in explicitly. See ``config.live_enabled``.
"""

__version__ = "0.1.0"
__status__ = "paper-default"
