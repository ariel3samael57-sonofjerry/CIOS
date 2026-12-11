#include <stddef.h>
static void matmul(double *C, const double *A, const double *B, size_t n) {
    for (size_t i = 0; i < n; i++)
        for (size_t j = 0; j < n; j++) {
            double s = 0.0;
            for (size_t k = 0; k < n; k++) s += A[i*n+k] * B[k*n+j];
            C[i*n+j] = s;
        }
}
int main(void) {
    double A[4] = {1,2,3,4}, B[4] = {5,6,7,8}, C[4];
    matmul(C, A, B, 2);
    return (C[0]==19.0 && C[3]==50.0) ? 0 : 1;
}
