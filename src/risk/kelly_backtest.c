double kelly_fraction_stub(double p, double b) { return p - (1.0 - p) / b; }

void position_sizing_backtest_variant(void) {
    double f = kelly_fraction_stub(0.6, 2.0);
    (void)f;
}
