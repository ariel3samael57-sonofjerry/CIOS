/* paper-only; no mainnet, no keys, no live */
static double uo(double *bp7, double *tr7, double *bp14, double *tr14, double *bp28, double *tr28) {
    double num = 4*(*bp7) + 2*(*bp14) + (*bp28);
    double den = 4*(*tr7) + 2*(*tr14) + (*tr28);
    return den > 0 ? 100.0 * num / den : 50.0;
}
