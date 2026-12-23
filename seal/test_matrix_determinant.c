#include <stdio.h>
#include <stdlib.h>

// Function to calculate the determinant of a 2x2 matrix
double determinant(double matrix[2][2]) {
    return matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0];
}

// Test function for the determinant calculation
void test_determinant() {
    double matrix1[2][2] = {{4, 7}, {2, 6}};
    double result1 = determinant(matrix1);
    printf("Determinant of matrix1: %f\n", result1);

    double matrix2[2][2] = {{1, 3}, {2, 4}};
    double result2 = determinant(matrix2);
    printf("Determinant of matrix2: %f\n", result2);
}

int main() {
    test_determinant();
    return 0;
}
