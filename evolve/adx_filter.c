int regime_adx_filter(double adx14) {
    const double thresh = 14.0;
    if (adx14 >= thresh) return 1;
    return 0;
}
