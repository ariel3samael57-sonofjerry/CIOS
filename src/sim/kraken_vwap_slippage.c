/* paper-only vwap slippage (testnet) */
double kraken_vwap_slippage(double vol, double px, double liq) {
    if (liq <= 0.0) return px;
    double slip = vol / liq * 0.0005;
    if (slip > 0.02) slip = 0.02;
    return px * (1.0 + slip);
}
