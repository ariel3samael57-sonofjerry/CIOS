void walk_forward(double *params, int n, double *out) {
    for (int w = 0; w < n - 2; w++) {
        double best = 0.0;
        for (int i = w; i < w + 2; i++) {
            if (params[i] > best) best = params[i];
        }
        out[w] = best;
    }
}
