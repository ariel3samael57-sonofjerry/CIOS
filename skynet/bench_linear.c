#include <stdio.h>
#include <stdlib.h>
#include <time.h>

static int solve_gauss(double *a, int n) {
    for (int i = 0; i < n; i++) {
        int max_row = i;
        for (int r = i + 1; r < n; r++) {
            if (a[r * n + i] > a[max_row * n + i]) max_row = r;
        }
        if (a[max_row * n + i] == 0.0) return 0;
        double *tmp = a[i * n];
        a[i * n] = a[max_row * n];
        a[max_row * n] = tmp;

        for (int r = i + 1; r < n; r++) {
            double factor = a[r * n + i] / a[i * n + i];
            for (int c = i; c < n; c++) {
                a[r * n + c] -= factor * a[i * n + c];
            }
        }
    }
    for (int i = n - 1; i >= 0; i--) {
        double sum = a[i * n + n];
        for (int c = i + 1; c < n; c++) {
            sum -= a[i * n + c] * a[c * n + n];
        }
        a[i * n + n] = sum / a[i * n + i];
    }
    return 1;
}

int main(void) {
    int n = 100;
    double *a = malloc(n * (n + 1) * sizeof(double));
    if (!a) return 1;
    for (int i = 0; i < n * (n + 1); i++) a[i] = 1.0;

    clock_t start = clock();
    int ok = solve_gauss(a, n);
    clock_t end = clock();

    printf("n=%d ok=%d time=%f\n", n, ok, (double)(end - start) / CLOCKS_PER_SEC);
    free(a);
    return ok ? 0 : 1;
}
