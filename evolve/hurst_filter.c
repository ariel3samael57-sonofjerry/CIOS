#include <math.h>
#include <stdint.h>

typedef struct {
    double exponent;
    int valid;
} HurstResult;

static double mean(const double *data, size_t n) {
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) sum += data[i];
    return sum / (double)n;
}

static double rmsd(const double *data, size_t n, double m) {
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        double d = data[i] - m;
        sum += d * d;
    }
    return sqrt(sum / (double)n);
}

HurstResult hurst_exponent(const double *returns, size_t n) {
    HurstResult res = {0.0, 0};
    if (n < 10) return res;

    double m = mean(returns, n);
    double R = 0.0, S = 0.0;
    double cumsum = 0.0;
    double min_cs = 0.0, max_cs = 0.0;

    for (size_t i = 0; i < n; i++) {
        cumsum += returns[i] - m;
        if (i == 0) { min_cs = cumsum; max_cs = cumsum; }
        else {
            if (cumsum < min_cs) min_cs = cumsum;
            if (cumsum > max_cs) max_cs = cumsum;
        }
    }
    R = max_cs - min_cs;
    S = rmsd(returns, n, m);

    if (S > 0.0) {
        res.exponent = log(R / S) / log((double)n);
        res.valid = 1;
    }
    return res;
}
