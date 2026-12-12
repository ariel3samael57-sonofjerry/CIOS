double kelly_vol(double p, double b, double vol) {
    double q = 1.0 - p;
    double f = (b * p - q) / b;
    if (vol > 0.05) f *= (1.0 - vol * 2.0);
    return f > 0.0 ? f : 0.0;
}
