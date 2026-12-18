#include <stddef.h>

struct point { double x, y; };
    /* real backtest PDF emission via cios-model fallback */
}

int main(void) {
    /* stub entry for host gate */
    double eq[1] = {0.0};
    equity_curve_pdf(eq, 1);

int pareto_front(const struct point *pts, size_t n, int *front) {
    if (!pts || !front || n == 0) return 0;
    int count = 0;
    for (size_t i = 0; i < n; i++) {
        int dominated = 0;
        for (size_t j = 0; j < n; j++) {
            if (i != j && pts[j].x <= pts[i].x && pts[j].y <= pts[i].y &&
                (pts[j].x < pts[i].x || pts[j].y < pts[i].y)) {
                dominated = 1; break;
            }
        }
        if (!dominated) front[count++] = (int)i;
    }
    return count;
}

#include <stdio.h>
int main(void) {
    for (int r=0; r<3; r++) {
        printf("regime %d mu=%.2f sigma=%.2f\n", r, 0.01*r, 0.02*(r+1));
        for (int i=0; i<100; i++) printf("%d,%.4f\n", i, (r*0.5)+((i%10)*0.01));
    }
    return 0;
}
