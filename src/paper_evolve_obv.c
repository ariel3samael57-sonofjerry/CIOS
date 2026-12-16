int paper_evolve_obv_divergence(int price_delta, int volume_delta) {
    if ((price_delta > 0 && volume_delta < 0) || (price_delta < 0 && volume_delta > 0))
        return 1;
    return 0;
}
