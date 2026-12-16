double cios_mae(double entry, double trough) {
    if (trough >= entry) return 0.0;
    return entry - trough;
}
