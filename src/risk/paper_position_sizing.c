double cios_paper_position_size(double balance, double risk_frac, double stop_dist) {
    if (stop_dist <= 0.0 || risk_frac <= 0.0 || balance <= 0.0) return 0.0;
    return (balance * risk_frac) / stop_dist;
}
