#include <stdio.h>
#include <stdlib.h>

typedef struct {
    int a;
    int b;
    double ohms;
} Resistor;

double solve_series(const Resistor *r, int n) {
    double total = 0.0;
    for (int i = 0; i < n; i++) {
        total += r[i].ohms;
    }
    return total;
}

double solve_parallel(const Resistor *r, int n) {
    if (n == 0) return 0.0;
    double inv_total = 0.0;
    for (int i = 0; i < n; i++) {
        if (r[i].ohms == 0.0) return 0.0;
        inv_total += 1.0 / r[i].ohms;
    }
    return 1.0 / inv_total;
}

int main(void) {
    Resistor series[3] = {
        {0, 1, 100.0},
        {1, 2, 200.0},
        {2, 3, 300.0}
    };
    Resistor parallel[2] = {
        {0, 1, 100.0},
        {0, 1, 200.0}
    };

    double s = solve_series(series, 3);
    double p = solve_parallel(parallel, 2);

    printf("series: %.2f ohms\n", s);
    printf("parallel: %.2f ohms\n", p);

    if (s != 600.0 || p != 66.66666666666667) {
        return 1;
    }
    return 0;
}
