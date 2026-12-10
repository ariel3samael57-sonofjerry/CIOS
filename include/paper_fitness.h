#ifndef PAPER_FITNESS_H
#define PAPER_FITNESS_H

double information_ratio(double ret, double bench, double track_err);

#endif
size_t paper_max_dd_duration(const double *equity, size_t n);

static inline size_t paper_max_dd_duration(const double *equity, size_t n) {
    size_t max_dur = 0, cur = 0;
    for (size_t i = 1; i < n; i++) if (equity[i] < equity[i-1]) { cur++; if (cur > max_dur) max_dur = cur; } else cur = 0;
    return max_dur;
}
