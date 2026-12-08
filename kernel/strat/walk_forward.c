/* paper-only walk-forward anchor opt */
int walk_forward_anchor_optimize(int *anchors, int n) {
    if (!anchors || n < 2) return -1;
    for (int i = 1; i < n; i++) anchors[i] += anchors[i-1] / 2;
    return 0;
}
