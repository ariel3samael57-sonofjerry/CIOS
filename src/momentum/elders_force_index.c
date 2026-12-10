double cios_elders_force(double close, double prev, double vol) {
    return (close - prev) * vol;
}
