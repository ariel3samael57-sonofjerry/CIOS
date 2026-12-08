#include "linalg.h"

int test_dot(void) {
    float a[3] = {1,2,3};
    float b[3] = {4,5,6};
    return dot(a,b,3) == 32.0f;
}

int test_norm(void) {
    float v[3] = {3,4,0};
    return norm(v,3) == 5.0f;
}

int main(void) {
    return !(test_dot() && test_norm());
}
