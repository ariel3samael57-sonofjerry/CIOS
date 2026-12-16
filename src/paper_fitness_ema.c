bool multi_tf_ema_aligned(double e1, double e2, double e3) {
    if (e1 > e2 && e2 > e3) return true;
    if (e1 < e2 && e2 < e3) return true;
    return false;
}
