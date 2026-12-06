// paper-only; no mainnet, no keys
double vol_target_size(double rv, double tv, double nav) {
    if (rv <= 0.0) return 0.0;
    double scale = tv / rv;
    if (scale > 2.0) scale = 2.0;
    return nav * scale;
}
