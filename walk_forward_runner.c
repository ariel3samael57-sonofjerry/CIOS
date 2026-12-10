// paper-only ADX filter
static int adx_threshold = 25;

int adx_filter_strength(int adx) {
    if (adx < adx_threshold) return 0;
    return 1;
}
