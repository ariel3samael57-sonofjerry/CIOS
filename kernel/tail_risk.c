// Tail risk metric: Conditional Value at Risk (CVaR)
// Computes the average of losses beyond the VaR at confidence level alpha (0<alpha<1).
// Returns 0.0 if n == 0 or alpha <= 0.0 or alpha >= 1.0.
// The returns array should contain profit/loss values (negative = loss).
// No dynamic allocation; uses simple selection algorithm (partial sort) O(n log n).

#include <stddef.h>

static void swap_double(double *a, double *b) {
    double tmp = *a;
    *a = *b;
    *b = tmp;
}

// Quickselect to find the k-th smallest element (0-indexed)
static double quickselect(double *arr, size_t n, size_t k) {
    size_t left = 0, right = n - 1;
    while (1) {
        if (left == right) return arr[left];
        // choose pivot as median of three
        size_t mid = left + (right - left) / 2;
        if (arr[mid] < arr[left]) swap_double(&arr[mid], &arr[left]);
        if (arr[right] < arr[left]) swap_double(&arr[right], &arr[left]);
        if (arr[right] < arr[mid]) swap_double(&arr[right], &arr[mid]);
        double pivot = arr[mid];
        swap_double(&arr[mid], &arr[right - 1]);
        size_t i = left, j = right - 1;
        while (1) {
            while (arr[++i] < pivot) {}
            while (arr[--j] > pivot) {}
            if (i >= j) break;
            swap_double(&arr[i], &arr[j]);
        }
        swap_double(&arr[i], &arr[right - 1]); // restore pivot
        if (k == i) return arr[i];
        if (k < i) {
            right = i - 1;

