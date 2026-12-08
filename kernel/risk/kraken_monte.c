/* paper kraken monte-carlo for vol-targeted sizing */
static int kraken_monte_carlo(int runs, double vol, double target) {
    double equity = 1.0;
    for (int i = 0; i < runs; i++) {
        double shock = (vol * 2.0) * ((i % 5) - 2) / 4.0;
        double pos = target / (vol + 0.0001);
        equity *= (1.0 + shock * pos);
        if (equity < 0.1) equity = 0.1;
    }
    return equity > 0.5 ? 0 : -1;
}
