#include <stdint.h>

// Define fixed-point type with 16 fractional bits
typedef int32_t fixed_point;

// Function to perform fixed-point matrix multiplication
void fixed_point_matrix_multiply(
    const fixed_point *A, size_t rows_A, size_t cols_A,
    const fixed_point *B, size_t rows_B, size_t cols_B,
    fixed_point *C, size_t rows_C, size_t cols_C) {

    if (cols_A != rows_B || rows_C != rows_A || cols_C != cols_B) {
        // Handle error: incompatible dimensions
        return;
    }

    for (size_t i = 0; i < rows_C; ++i) {
        for (size_t j = 0; j < cols_C; ++j) {
            C[i * cols_C + j] = 0;
            for (size_t k = 0; k < cols_A; ++k) {
                C[i * cols_C + j] += A[i * cols_A + k] * B[k * cols_B + j];
            }
        }
    }
}

// Example usage
int main() {
    fixed_point A[2][2] = {{1, 2}, {3, 4}};
    fixed_point B[2][2] = {{5, 6}, {7, 8}};
    fixed_point C[2][2];

    fixed_point_matrix_multiply(&A[0][0], 2, 2, &B[0][0], 2, 2, &C[0][0], 2, 2);

    return 0;
}
