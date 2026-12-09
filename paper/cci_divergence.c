double paper_cci_divergence(const double *tp, const double *sma, int len) {
    if (len < 20) return 0.0;
    double md = 0.0;
    for (int i = 0; i < len; i++) md += (tp[i] > sma[i] ? tp[i] - sma[i] : sma[i] - tp[i]);
    double cci = (0.015 * (tp[len-1] - sma[len-1])) / (md / len);
    return (cci > 100.0 || cci < -100.0) ? cci : 0.0;
}
