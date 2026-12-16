int paper_adx_threshold(int adx) {
    if (adx < 25) return 0;
    return 1;
}
