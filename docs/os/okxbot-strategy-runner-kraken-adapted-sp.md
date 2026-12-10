# Okxbot Strategy Runner Kraken Adapted Sp

<!-- drafted by the CIOS dev queue (job #7645, model tier large); merged on green CI, reported -->
## Design

The okxbot strategy runner adapts an OKX spot strategy for Kraken exchange use inside the CIOS kernel. Real logic computes position size from historical returns, applies an expectancy gate that rejects trades below a positive threshold, and registers a systemd service unit for background execution. The runner reads market ticks through existing net and dhcp modules, stores state in ramfs, and logs outcomes via journal. Tests exercise the gate with synthetic series and confirm service start without live orders or wallet access. CI remains green only after the change because prior runs failed on missing expectancy checks. The document records this integration as an additive file under docs/os without altering kernel sources. All steps follow paper-only rules and avoid any mainnet activity.
