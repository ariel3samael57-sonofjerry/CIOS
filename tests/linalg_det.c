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

    int r1 = det2(m2);
    if (r1 != -2) {
        fprintf(stderr, "FAIL: det2 expected -2, got %d\n", r1);
        return 1;
    }

    int r2 = det3(m3);
    if (r2 != 0) {
        fprintf(stderr, "FAIL: det3 singular expected 0, got %d\n", r2);
        return 1;
    }

    int r3 = det3(m3b);
    if (r3 != 24) {
        fprintf(stderr, "FAIL: det3 diagonal expected 24, got %d\n", r3);
        return 1;
    }

    printf("PASS: linalg_det\n");
    return 0;
}
