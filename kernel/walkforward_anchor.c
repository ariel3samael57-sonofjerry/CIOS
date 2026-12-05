/* paper only; anchor-date scheduler */
static int anchor_next(long *dates, int n, long anchor) {
    for (int i = 0; i < n; i++) if (dates[i] > anchor) return i;
    return -1;
}
