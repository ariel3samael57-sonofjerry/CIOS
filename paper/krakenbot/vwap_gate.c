// paper-only VWAP deviation gate
int vwap_dev_gate(double vwap, double px, double thr) {
    if (vwap <= 0) return 0;
    double d = (px > vwap) ? (px - vwap) : (vwap - px);
    return (d / vwap) <= thr;
}
