double williams_r(double hh, double ll, double close, int period) {
    if (hh == ll) return -50.0;
    double wr = (hh - close) / (hh - ll) * -100.0;
    return wr;
}
