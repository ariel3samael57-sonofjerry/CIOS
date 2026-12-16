#include <stdint.h>

int volume_spike_entry(double vol, double avg, double thresh) {
    if (vol > avg * thresh) return 1;
    return 0;
}

int run_paper_backtest(const double *vols, const double *avgs, double thresh, int n) {
    int entries = 0;
    for (int i = 0; i < n; i++) entries += volume_spike_entry(vols[i], avgs[i], thresh);
    return entries;
}
