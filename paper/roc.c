/* paper-only rate-of-change oscillator (testnet) */
double paper_roc(double cur, double prev) {
    if (prev == 0.0) return 0.0;
    return (cur - prev) / prev;
}
