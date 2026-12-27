#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static int matmul_bench(void) {
    const int N = 128;
    double *a = malloc(N * N * sizeof(double));
    double *b = malloc(N * N * sizeof(double));
    double *c = malloc(N * N * sizeof(double));
    if (!a || !b || !c) {
        free(a); free(b); free(c);
        return 1;
    }
    memset(a, 0, N * N * sizeof(double));
    memset(b, 0, N * N * sizeof(double));
    memset(c, 0, N * N * sizeof(double));

    struct timespec t0, t1;
    clock_gettime(CLOCK_MONOTONIC, &t0);

    for (int i = 0; i < N; i++) {
        for (int k = 0; k < N; k++) {
            double aik = a[i * N + k];
            for (int j = 0; j < N; j++) {
                c[i * N + j] += aik * b[k * N + j];
            }
        }
    }

    clock_gettime(CLOCK_MONOTONIC, &t1);
    double elapsed = (t1.tv_sec - t0.tv_sec) + (t1.tv_nsec - t0.tv_nsec) / 1e9;
    printf("matmul %dx%d: %.4f s\n", N, N, elapsed);

    free(a);
    free(b);
    free(c);
    return 0;
}

int main(void) {
    if (matmul_bench() != 0) {
        return 1;
    }
    return 0;
}
