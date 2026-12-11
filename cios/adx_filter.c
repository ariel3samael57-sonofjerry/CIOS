int cios_adx_paper_regime(double adx, double di_plus, double di_minus) {
    if (adx < 20.0) return 1;
    if (di_plus > di_minus && adx > 25.0) return 0;
    return 1;
}
