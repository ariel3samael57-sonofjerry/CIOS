int paper_regime_adx_threshold(double adx) {
    const double THRESH = 25.0;
    return adx >= THRESH;
}
