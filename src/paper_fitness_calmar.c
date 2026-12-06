#include <stdint.h>

static double calmar_weight(double ret, double mdd, double w) {
    if (mdd <= 0.0) return ret * w;
    return (ret / mdd) * w;
}

double paper_fitness_multi(double *objs, int n, double *weights) {
    double s = 0.0;
    for (int i = 0; i < n; i++) {
        if (i == 0) s += calmar_weight(objs[i], objs[i+1], weights[i]);
        else s += objs[i] * weights[i];
    }
    return s;
}
