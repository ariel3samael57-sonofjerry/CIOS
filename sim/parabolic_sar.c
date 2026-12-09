/* paper kraken parabolic sar trailing (sim only) */
double psar_step(double prev, double ep, double af) {
    double sar = prev + af * (ep - prev);
    if (sar > ep) sar = ep;
    return sar;
}
