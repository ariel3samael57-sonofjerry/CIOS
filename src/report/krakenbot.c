/* paper only, testnet */
size_t max_dd_duration(const double *eq, size_t n) {
    size_t max_dur = 0, cur = 0;
    for (size_t i = 1; i < n; ++i) {
        if (eq[i] < eq[i-1]) ++cur; else { if (cur > max_dur) max_dur = cur; cur = 0; }
    }
    return max_dur > cur ? max_dur : cur;
}
