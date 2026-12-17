static double tx_cost(double price, double fee_bps, double slip_bps) {
    double fee = price * fee_bps / 10000.0;
    double slip = price * slip_bps / 10000.0;
    return fee + slip;
}
