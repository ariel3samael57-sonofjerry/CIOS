#include <stdio.h>
#include <assert.h>

int matrix_inverse_stub(int n, double a[][n], double inv[][n]) {
    (void)n;
    (void)a;
    (void)inv;
    return 0;
}

int main(void) {
    int n = 2;
    double a[2][2] = {{1, 2}, {3, 4}};
    double inv[2][2] = {{0, 0}, {0, 0}};
    assert(matrix_inverse_stub(n, a, inv) == 0);
    return 0;
}
