#include <stdio.h>
static double wsum(const double *w, int n) {
    double s = 0; for (int i = 0; i < n; i++) s += w[i]; return s;
}
int main(void) {
    double a[] = {0.4, 0.3, 0.3}, b[] = {0.5, 0.25, 0.25};
    printf("%f %f\n", wsum(a, 3), wsum(b, 3));
    return 0;
}
#include "test.h"

int test_fitness_ablation(void) {
    /* paper-only weighting variant unit tests */
    if (weight_ablate(0.5, 0.1) != 0.45) return 1;
    if (weight_ablate(1.0, 0.0) != 1.0) return 1;
    return 0;
}

TEST(fitness_ablation, test_fitness_ablation);
