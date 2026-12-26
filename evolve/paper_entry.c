bool paper_evolve_entry_filter(float adx_slope, float threshold) {
    if (adx_slope <= threshold) return false;
    return true;
}
