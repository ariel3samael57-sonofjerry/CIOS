#include <stdio.h>
#include <stdlib.h>

// Function to perform matrix addition
void matrix_add(int rows, int cols, int **A, int **B, int **C) {
    for (int i = 0; i < rows; i++) {
        for (int j = 0; j < cols; j++) {
            C[i][j] = A[i][j] + B[i][j];
        }
    }
}

// Function to print a matrix
void print_matrix(int rows, int cols, int **matrix) {
    for (int i = 0; i < rows; i++) {
        for (int j = 0; j < cols; j++) {
            printf("%d ", matrix[i][j]);
        }
        printf("\n");
    }
}

int main() {
    int rows = 2;
    int cols = 2;
    int **A = malloc(rows * sizeof(int *));
    int **B = malloc(rows * sizeof(int *));
    int **C = malloc(rows * sizeof(int *));

    // Initialize matrices
    for (int i = 0; i < rows; i++) {
        A[i] = malloc(cols * sizeof(int));
        B[i] = malloc(cols * sizeof(int));
        C[i] = malloc(cols * sizeof(int));
    }

    // Fill matrices with values
    A[0][0] = 1; A[0][1] = 2;
    A[1][0] = 3; A[1][1] = 4;
    B[0][0] = 5; B[0][1] = 6;
    B[1][0] = 7; B[1][1] = 8;

    // Perform matrix addition
    matrix_add(rows, cols, A, B, C);

    // Print results
    printf("Matrix A:\n");
    print_matrix(rows, cols, A);
    printf("Matrix B:\n");
    print_matrix(rows, cols, B);
    printf("Resultant Matrix C:\n");
    print_matrix(rows, cols, C);

    // Free allocated memory
    for (int i = 0; i < rows; i++) {
        free(A[i]);
        free(B[i]);
        free(C[i]);
    }
    free(A);
    free(B);
    free(C);

    return 0;
}
