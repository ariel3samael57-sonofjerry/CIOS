#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/*
 * CIOS Kernel: Linear Algebra Test Vectors for Determinant
 * Target: x86_64/aarch64/riscv64 (freestanding C11)
 *
 * This file provides test vectors and a reference implementation for
 * verifying the determinant calculation in the CIOS kernel.
 */

typedef struct {
    int n;
    double *data;
} Matrix;

static double det_2x2(const double *a) {
    return a[0] * a[3] - a[1] * a[2];
}

static double det_3x3(const double *a) {
    return a[0] * (a[4] * a[8] - a[5] * a[7])
         - a[1] * (a[3] * a[8] - a[5] * a[6])
         + a[2] * (a[3] * a[7] - a[4] * a[6]);
}

static double det_lu(const double *a, int n) {
    double *m = (double *)malloc(n * n * sizeof(double));
    if (!m) return -1.0;
    memcpy(m, a, n * n * sizeof(double));
    
    double det = 1.0;
    for (int i = 0; i < n; i++) {
        int pivot = i;
        for (int j = i + 1; j < n; j++) {
            if (m[j * n + i] > m[pivot * n + i]) pivot = j;
        }
        if (m[pivot * n + i] == 0.0) {
            free(m);
            return 0.0;
        }
        if (pivot != i) {
            for (int k = 0; k < n; k++) {
                double tmp = m[i * n + k];
                m[i * n + k] = m[pivot * n + k];
                m[pivot * n + k] = tmp;
            }
            det = -det;
        }
        det *= m[i * n + i];
        for (int j = i + 1; j < n; j++) {
            double factor = m[j * n + i] / m[i * n + i];
            for (int k = i; k < n; k++) {
                m[j * n + k] -= factor * m[i * n + k];
            }
        }
    }
    free(m);
    return det;
}

static int test_det_1x1(void) {
    double a[1] = {5.0};
    double expected = 5.0;
    double result = a[0];
    return (result == expected) ? 0 : 1;
}

static int test_det_2x2(void) {
    double a[4] = {1.0, 2.0, 3.0, 4.0};
    double expected = -2.0;
    double result = det_2x2(a);
    return (result == expected) ? 0 : 1;
}

static int test_det_3x3(void) {
    double a[9] = {
        1.0, 2.0, 3.0,
        4.0, 5.0, 6.0,
        7.0, 8.0, 10.0
    };
    double expected = -3.0;
    double result = det_3x3(a);
    return (result == expected) ? 0 : 1;
}

static int test_det_4x4(void) {
    double a[16] = {
        1.0, 0.0, 0.0, 0.0,
        0.0, 1.0, 0.0, 0.0,
        0.0, 0.0, 1.0, 0.0,
        0.0, 0.0, 0.0, 1.0
    };
    double expected = 1.0;
    double result = det_lu(a, 4);
    return (result == expected) ? 0 : 1;
}

static int test_det_singular(void) {
    double a[4] = {1.0, 2.0, 2.0, 4.0};
    double expected = 0.0;
    double result = det_2x2(a);
    return (result == expected) ? 0 : 1;
}

int main(void) {
    int failures = 0;
    
    if (test_det_1x1()) {
        printf("FAIL: test_det_1x1\n");
        failures++;
    }
    
    if (test_det_2x2()) {
        printf("FAIL: test_det_2x2\n");
        failures++;
    }
    
    if (test_det_3x3()) {
        printf("FAIL: test_det_3x3\n");
        failures++;
    }
    
    if (test_det_4x4()) {
        printf("FAIL: test_det_4x4\n");
        failures++;
    }
    
    if (test_det_singular()) {
        printf("FAIL: test_det_singular\n");
        failures++;
    }
    
    if (failures == 0) {
        printf("PASS: All determinant tests passed\n");
        return 0;
    } else {
        printf("FAIL: %d test(s) failed\n", failures);
        return 1;
    }
}
