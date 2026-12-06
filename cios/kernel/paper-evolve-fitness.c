#include <stdio.h>
#include <stdlib.h>
#include <math.h>

// Function to compute the correlation matrix of a given dataset
void compute_correlation_matrix(double **data, int rows, int cols) {
    double *mean = malloc(cols * sizeof(double));
    double **covariance = malloc(rows * sizeof(double *));
    for (int i = 0; i < rows; i++) {
        covariance[i] = malloc(cols * sizeof(double));
    }

    // Calculate mean
    for (int j = 0; j < cols; j++) {
        mean[j] = 0;
        for (int i = 0; i < rows; i++) {
            mean[j] += data[i][j];
        }
        mean[j] /= rows;
    }

    // Calculate covariance matrix
    for (int i = 0; i < rows; i++) {
        for (int j = 0; j < cols; j++) {
            covariance[i][j] = 0;
            for (int k = 0; k < rows; k++) {
                covariance[i][j] += (data[k][i] - mean[j]) * (data[k][j] - mean[j]);
            }
            covariance[i][j] /= rows;
        }
    }

    // Print the correlation matrix
    printf("Correlation Matrix:\n");
    for (int i = 0; i < rows; i++) {
        for (int j = 0; j < cols; j++) {
            printf("%f ", covariance[i][j]);
        }
        printf("\n");
    }

    free(mean);
    for (int i = 0; i < rows; i++) {
        free(covariance[i]);
    }
    free(covariance);
}
