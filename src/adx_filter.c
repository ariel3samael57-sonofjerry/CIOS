// ADX trend detection filter
// Returns 1 if ADX indicates a trending market, 0 otherwise.
// Parameters:
//   adx    - Average Directional Index value (non-negative)
//   cutoff - threshold above which market is considered trending
// The function clamps negative ADX to 0.
int adx_is_trending(double adx, double cutoff) {
    if (adx < 0.0) {
        adx = 0.0;
    }
    return (adx >= cutoff) ? 1 : 0;
}
