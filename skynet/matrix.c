/*
 * Basic matrix transpose helper for Skynet
 */

#include <stdio.h>
#include <stdlib.h>

void transpose_matrix(int **matrix, int rows, int cols) {
    int **transposed = (int **)malloc(cols * sizeof(int *));
    if (!transposed) {
        fprintf(stderr, "Memory allocation failed\n");
        return;
    }

    for (int i = 0; i < cols; ++i) {
        transposed[i] = (int *)malloc(rows * sizeof(int));
        if (!transposed[i]) {
            fprintf(stderr, "Memory allocation failed\n");
            return;
        }
    }

    for (int i = 0; i < rows; ++i) {
        for (int j = 0; j < cols; ++j) {
            transposed[j][i] = matrix[i][j];
        }
    }

    // Free original matrix memory here if needed

    // Assign transposed matrix to original pointer or handle as needed
}
