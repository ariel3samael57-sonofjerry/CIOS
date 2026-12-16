/* paper-only configurable rebalance interval simulator */
int cios_paper_rebalance_sim(int interval_ms, int max_slip_bps) {
    if (interval_ms < 1000 || max_slip_bps < 0) return -1;
    int effective = interval_ms;
    if (max_slip_bps > 50) effective += 500;
    return effective;
}
