#include <stdio.h>
#include <math.h>

#define EPS 1e-9

static int check_double(double a, double b) {
    return fabs(a - b) < EPS;
}

int main(void) {
    int failures = 0;

    // Vector addition
    double v1[3] = {1.0, 2.0, 3.0};
    double v2[3] = {4.0, 5.0, 6.0};
    double vsum[3];
    for (int i = 0; i < 3; i++) vsum[i] = v1[i] + v2[i];
    if (!check_double(vsum[0], 5.0) || !check_double(vsum[1], 7.0) || !check_double(vsum[2], 9.0)) {
        printf("FAIL: vector_add\n");
        failures++;
    }

    // Dot product
    double dot = 0.0;
    for (int i = 0; i < 3; i++) dot += v1[i] * v2[i];
    if (!check_double(dot, 32.0)) {
        printf("FAIL: dot_product\n");
        failures++;
    }

    // Matrix-vector multiplication (2x2)
    double m[2][2] = {{1.0, 2.0}, {3.0, 4.0}};
    double vec[2] = {5.0, 6.0};
    double res[2];
    for (int i = 0; i < 2; i++) {
        res[i] = 0.0;
        for (int j = 0; j < 2; j++) res[i] += m[i][j] * vec[j];
    }
    if (!check_double(res[0], 17.0) || !check_double(res[1], 39.0)) {
        printf("FAIL: mat_vec_mul\n");
        failures++;
    }

    if (failures == 0) printf("PASS\n");
    return failures;
}
