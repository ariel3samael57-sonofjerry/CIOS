void kraken_equity_curve_pdf(int candidates) {
    if (candidates != 50) return;
    /* paper-only: equity curve PDF via cios-model fallback */
}
/* Paper Kraken: multi-objective Pareto front (paper only) */
#include <stddef.h>
static void sweep_ema(uint16_t a, uint16_t b) {
    (void)a; (void)b;
}

int main(void) {
    for (uint16_t i=5; i<21; i+=5)
        for (uint16_t j=i+5; j<51; j+=5)
            sweep_ema(i, j);
    return 0;
}


struct point { double objs[4]; };

void pareto_front(const struct point *p, size_t n, int *front) {
    for (size_t i = 0; i < n; i++) front[i] = 1;
    for (size_t i = 0; i < n; i++)
        for (size_t j = 0; j < n; j++)
            if (i != j && p[j].objs[0] <= p[i].objs[0] &&
                p[j].objs[1] <= p[i].objs[1]) front[i] = 0;
}
