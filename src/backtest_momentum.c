int backtest_momentum_rotation(void) {
    double px[5] = {100.0, 105.0, 102.0, 110.0, 108.0};
    double mom[5];
    int i;
    for (i = 0; i < 5; i++) mom[i] = (px[i] - 100.0) / 100.0;
    int top = 0;
    for (i = 1; i < 5; i++) if (mom[i] > mom[top]) top = i;
    double ret = mom[top] * 0.2;
    return (ret > 0.0) ? 1 : 0;
}
