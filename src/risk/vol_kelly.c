/* paper-only, simulation */
double vol_kelly(double win_p, double b, double vol) {
    if (vol <= 0.0) return 0.0;
    double k = win_p - (1.0 - win_p) / b;
    return k / (vol * vol);
}
