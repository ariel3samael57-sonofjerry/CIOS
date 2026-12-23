#include <stdio.h>

// Function to calculate the mean of an array
double calculate_mean(double arr[], int n) {
    double sum = 0;
    for (int i = 0; i < n; i++) {
        sum += arr[i];
    }
    return sum / n;
}

// Function to calculate the median of an array
double calculate_median(double arr[], int n) {
    qsort(arr, n, sizeof(double), (int (*)(const void *, const void *))strcmp);
    if (n % 2 != 0)
        return arr[n / 2];
    else
        return (arr[(n - 1) / 2] + arr[n / 2]) / 2.0;
}

// Function to calculate the mode of an array
double calculate_mode(double arr[], int n) {
    // This is a simple implementation assuming unique modes
    double max_count = 0;
    double mode = arr[0];
    for (int i = 0; i < n; i++) {
        int count = 1;
        for (int j = i + 1; j < n; j++) {
            if (arr[i] == arr[j])
                count++;
        }
        if (count > max_count) {
            max_count = count;
            mode = arr[i];
        }
    }
    return mode;
}
