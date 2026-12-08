double vwap_price_dev(const double *prices, const double *vols, size_t n) {
    double vwap = 0.0, total_vol = 0.0;
    for (size_t i = 0; i < n; i++) {
        vwap += prices[i] * vols[i];
        total_vol += vols[i];
    }
    vwap /= total_vol;
    return vwap; /* deviation metric stub */
}
