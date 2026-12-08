void pareto_refine(double *w, int n) {
    /* multi-objective paper fitness */
    for (int i = 0; i < n; i++) w[i] *= 0.99;
}
