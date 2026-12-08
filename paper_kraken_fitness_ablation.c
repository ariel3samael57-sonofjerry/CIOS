double fitness_ablation(double ret, double dd) {
    /* Sortino term removed for ablation */
    if (dd <= 0.0) return ret;
    return ret / dd;
}
