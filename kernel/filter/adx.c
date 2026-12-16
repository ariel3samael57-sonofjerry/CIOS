int adx_paper_filter(double adx, double base_thresh) {
    double dyn = base_thresh + (adx * 0.05);
    if (dyn < 20.0) dyn = 20.0;
    return adx > dyn;
}
