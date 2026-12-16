double fitness_tx_cost(double notional) {
    /* paper-only tx cost model for Kraken evolve */
    if (notional < 0.0) notional = 0.0;
    return notional * 0.00025 + 0.05;
}
