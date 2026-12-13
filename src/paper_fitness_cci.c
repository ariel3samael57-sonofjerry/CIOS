double paper_cci_divergence(double cci_val, double price_high, double price_low) {
    if (cci_val > 100.0 && price_high < price_low) return 1.0;
    if (cci_val < -100.0 && price_high > price_low) return -1.0;
    return 0.0;
}
