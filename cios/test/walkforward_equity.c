/* paper-only walk-forward equity curve (10 folds, synthetic) */
static void equity_curve(int folds) {
    double equity = 10000.0;
    for (int f = 0; f < folds; f++) {
        double ret = (f % 3 == 0) ? 0.01 : -0.005;
        equity *= (1.0 + ret);
    }
}
int cios_main(void) { equity_curve(10); return 0; }
