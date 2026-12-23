#include <seal/stdtypes.h>

// Helper function to calculate the determinant of a 2x2 matrix
double matrix_determinant(double a, double b, double c, double d) {
    return (a * d) - (b * c);
}

// Helper function to calculate the determinant of a 3x3 matrix using cofactor expansion
double matrix_determinant_3x3(double a11, double a12, double a13,
                               double a21, double a22, double a23,
                               double a31, double a32, double a33) {
    return a11 * matrix_determinant(a22, a23, a32, a33) -
           a12 * matrix_determinant(a21, a23, a31, a33) +
           a13 * matrix_determinant(a21, a22, a31, a32);
}

// Example usage
int main() {
    double det = matrix_determinant(1, 2, 3, 4);
    printf("Determinant: %f\n", det);
    return 0;
}
