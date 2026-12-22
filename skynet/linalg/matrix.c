#include <stdio.h>
#include <stdlib.h>

void transpose_matrix(int rows, int cols, int *matrix) {
    int **transposed = (int **)malloc(cols * sizeof(int *));
    for (int i = 0; i < cols; ++i) {
        transposed[i] = (int *)malloc(rows * sizeof(int));
    }

    for (int i = 0; i < rows; ++i) {
        for (int j = 0; j < cols; ++j) {
            transposed[j][i] = matrix[i * cols + j];
        }
    }

    // Print the transposed matrix
    for (int i = 0; i < cols; ++i) {
        for (int j = 0; j < rows; ++j) {
            printf("%d ", transposed[i][j]);
        }
        printf("\n");
    }

    // Free allocated memory
    for (int i = 0; i < cols; ++i) {
        free(transposed[i]);
    }
    free(transposed);
}

int main() {
    int matrix[] = {1, 2, 3, 4};
    transpose_matrix(2, 2, matrix);
    return 0;
}
