#include <stdio.h>
#include <math.h>
#include <string.h>

static int test_vector_norm(void) {
    double vec[3] = {3.0, 4.0, 0.0};
    double norm = 0.0;
    for (int i = 0; i < 3; i++) {
        norm += vec[i] * vec[i];
    }
    norm = sqrt(norm);
    if (fabs(norm - 5.0) > 1e-9) {
        return 1;
    }
    return 0;
}

static int test_exponentiation(void) {
    double base = 2.0;
    double exp = 10.0;
    double result = pow(base, exp);
    if (fabs(result - 1024.0) > 1e-9) {
        return 1;
    }
    return 0;
}

int main(void) {
    int failures = 0;
    
    if (test_vector_norm() != 0) {
        printf("FAIL: test_vector_norm\n");
        failures++;
    } else {
        printf("PASS: test_vector_norm\n");
    }

    if (test_exponentiation() != 0) {
        printf("FAIL: test_exponentiation\n");
        failures++;
    } else {
        printf("PASS: test_exponentiation\n");
    }

    return failures;
}
