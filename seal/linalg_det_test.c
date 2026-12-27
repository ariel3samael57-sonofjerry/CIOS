#include <stdio.h>
#include <stdlib.h>

static int det2(int a[2][2]) {
    return a[0][0] * a[1][1] - a[0][1] * a[1][0];
}

static int det3(int a[3][3]) {
    return a[0][0] * (a[1][1] * a[2][2] - a[1][2] * a[2][1])
         - a[0][1] * (a[1][0] * a[2][2] - a[1][2] * a[2][0])
         + a[0][2] * (a[1][0] * a[2][1] - a[1][1] * a[2][0]);
}

int main(void) {
    int m2[2][2] = {{1, 2}, {3, 4}};
    int m3[3][3] = {{1, 2, 3}, {4, 5, 6}, {7, 8, 9}};
    int m3b[3][3] = {{2, 0, 0}, {0, 3, 0}, {0, 0, 4}};

    int ok = 1;

    if (det2(m2) != -2) {
        fprintf(stderr, "FAIL: det2 expected -2, got %d\n", det2(m2));
        ok = 0;
    }

    if (det3(m3) != 0) {
        fprintf(stderr, "FAIL: det3 singular expected 0, got %d\n", det3(m3));
        ok = 0;
    }

    if (det3(m3b) != 24) {
        fprintf(stderr, "FAIL: det3 diagonal expected 24, got %d\n", det3(m3b));
        ok = 0;
    }

    if (ok) {
        printf("PASS: linalg_det_test\n");
        return 0;
    }

    return 1;
}
