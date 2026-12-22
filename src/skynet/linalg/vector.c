#include "vector.h"

// Function to compute the dot product of two vectors
double vector_dot_product(const double* vec1, const double* vec2, size_t length) {
    double result = 0.0;
    for (size_t i = 0; i < length; ++i) {
        result += vec1[i] * vec2[i];
    }
    return result;
}

// Test function to verify the correctness of vector_dot_product
void test_vector_dot_product() {
    double vec1[] = {1.0, 2.0, 3.0};
    double vec2[] = {4.0, 5.0, 6.0};
    size_t length = sizeof(vec1) / sizeof(vec1[0]);
    double expected = 32.0;
    double result = vector_dot_product(vec1, vec2, length);
    if (result != expected) {
        printf("Test failed: Expected %f, got %f\n", expected, result);
    } else {
        printf("Test passed: Result %f\n", result);
    }
}

int main() {
    test_vector_dot_product();
    return 0;
}
