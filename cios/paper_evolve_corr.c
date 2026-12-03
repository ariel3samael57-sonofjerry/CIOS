#include <stdint.h>
#include <math.h>

typedef struct {
    double *data;
    uint32_t n;
} Series;

static double corr(const Series *a, const Series *b) {
    if (a->n < 2 || b->n < 2) return 0.0;
    double ma = 0.0, mb = 0.0;
    for (uint32_t i = 0; i < a->n; i++) { ma += a->data[i]; mb += b->data[i]; }
    ma /= (double)a->n; mb /= (double)b->n;
    double num = 0.0, da = 0.0, db = 0.0;
    for (uint32_t i = 0; i < a->n; i++) {
        double xa = a->data[i] - ma;
        double xb = b->data[i] - mb;
        num += xa * xb;
        da += xa * xa;
        db += xb * xb;
    }
    double den = sqrt(da * db);
    return den > 1e-12 ? num / den : 0.0;
}

static double corr_penalty(const Series *s, uint32_t m) {
    double max_c = 0.0;
    for (uint32_t i = 0; i < m; i++) {
        for (uint32_t j = i + 1; j < m; j++) {
            double c = fabs(corr(&s[i], &s[j]));
            if (c > max_c) max_c = c;
        }
    }
    return max_c;
}

double fitness_with_corr(const Series *s, uint32_t m, double base_fit) {
    double penalty = corr_penalty(s, m);
    return base_fit * (1.0 - 0.5 * penalty);
}

int main(void) {
    double d1[4] = {1.0, 2.0, 3.0, 4.0};
    double d2[4] = {4.0, 3.0, 2.0, 1.0};
    Series s[2] = {{d1, 4}, {d2, 4}};
    double f = fitness_with_corr(s, 2, 1.0);
    (void)f;
    return 0;
}
