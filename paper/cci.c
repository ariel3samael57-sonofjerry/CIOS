/* paper-only indicator: Paper or testnet only. No mainnet, no real wallets or keys, no secrets, no start-live. */
static double cci(double tp, double sma, double md) {
    if (md == 0.0) return 0.0;
    return (tp - sma) / (0.015 * md);
}
