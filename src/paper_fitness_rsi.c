static double rsi_tuner(double rsi, double fit) {
    if (rsi > 70.0) return fit * 0.95;
    if (rsi < 30.0) return fit * 1.05;
    return fit;
}
