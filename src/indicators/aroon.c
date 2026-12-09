/* paper only */
static double aroon(double *h, double *l, int p, int n) {
    int hu = 0, hd = 0; double mh = h[0], ml = l[0];
    for (int i = 1; i < n && i <= p; ++i) {
        if (h[i] > mh) { mh = h[i]; hu = i; }
        if (l[i] < ml) { ml = l[i]; hd = i; }
    }
    double up = ((p - hu) * 100.0) / p;
    double dn = ((p - hd) * 100.0) / p;
    return up - dn;
}
