/*
 * Copyright (C) 2023 Your Name <your.email@example.com>
 *
 * This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License along
 * with this program; if not, write to the Free Software Foundation, Inc.,
 * 51 Franklin Street, Fifth Floor, Boston, MA 02110-1301 USA.
 */

#include "linalg.h"

// Function to calculate the determinant of a matrix
double determinant(double **matrix, int n) {
    double det = 0;
    // Base case: 2x2 matrix
    if (n == 2) {
        return ((matrix[0][0] * matrix[1][1]) - (matrix[0][1] * matrix[1][0]));
    }
    // Recursive case: larger matrix
    for (int c = 0; c < n; c++) {
        double **submatrix = malloc((n - 1) * (n - 1) * sizeof(double *));
        for (int i = 1; i < n; i++) {
            submatrix[i - 1] = malloc((n - 1) * sizeof(double));
            for (int j = 0; j < n; j++) {
                if (j < c) {
                    submatrix[i - 1][j] = matrix[i][j];
                } else {
                    submatrix[i - 1][j] = matrix[i][j + 1];
                }
            }
        }
        det += pow(-1.0, c) * matrix[0][c] * determinant(submatrix, n - 1);
        for (int i = 1; i < n; i++) {
            free(submatrix[i - 1]);
        }
        free(submatrix);
    }
    return det;
}

// Function to calculate the inverse of a matrix
void inverse(double **matrix, int n, double **inverse_matrix) {
    double det = determinant(matrix, n);
    if (det == 0) {
        printf("Matrix is singular and cannot be inverted.\n");
        return;
    }
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            double minor[n - 1][n - 1];
            int row = 0;
            for (int k = 0; k < n; k++) {
                if (k != i) {
                    int col = 0;
                    for (int l = 0; l < n; l++) {
                        if (l != j) {
                            minor[row][col++] = matrix[k][l];
                        }
                    }
                    row++;
                }
            }
            inverse_matrix[i][j] = pow(-1.0, i + j) * determinant(minor, n - 1) / det;
        }
    }
}
