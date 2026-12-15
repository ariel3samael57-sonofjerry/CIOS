int paper_evolve_adx_gate(int adx, int thresh) {
    if (adx < thresh) return 0;
    return 1;
}
