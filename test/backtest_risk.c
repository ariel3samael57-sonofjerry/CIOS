int fixed_vs_dynamic(double fixed, double dyn, double equity) {
    double f = equity * fixed;
    double d = equity * dyn;
    return f > d ? 1 : (f < d ? -1 : 0);
}
