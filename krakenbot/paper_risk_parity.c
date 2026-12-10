float cios_paper_risk_parity(const float *vols, int n_assets) {
    if (n_assets <= 0) return 0.0f;
    float inv_sum = 0.0f;
    for (int i = 0; i < n_assets; i++) {
        if (vols[i] > 0.0f) inv_sum += 1.0f / vols[i];
    }
    if (inv_sum <= 0.0f) return 0.0f;
    return 1.0f / inv_sum;
}
