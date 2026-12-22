#include <math.h>

// Calculate the Euclidean norm of a vector
double vector_norm(double *vector, size_t length) {
    double sum = 0.0;
    for (size_t i = 0; i < length; ++i) {
        sum += vector[i] * vector[i];
    }
    return sqrt(sum);
}

// Unit tests for vector_norm
void test_vector_norm() {
    double vec1[] = {3.0, 4.0};
    assert(fabs(vector_norm(vec1, 2) - 5.0) < 1e-9);

    double vec2[] = {1.0, 2.0, 3.0};
    assert(fabs(vector_norm(vec2, 3) - sqrt(14)) < 1e-9);

    double vec3[] = {0.0, 0.0, 0.0};
    assert(fabs(vector_norm(vec3, 3) - 0.0) < 1e-9);

    printf("All vector_norm tests passed.\n");
}

int main() {
    test_vector_norm();
    return 0;
}
