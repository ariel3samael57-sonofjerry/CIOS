int paper_regime_adx_threshold(int adx) {
    const int thresh = 25;
    return adx >= thresh;
}

int regime_filter(int adx, int slope) {
	return regime_adx_slope(adx, slope);
}
