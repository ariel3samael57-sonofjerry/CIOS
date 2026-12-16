#include <stdbool.h>

bool skynet_vector_pass(void) {
    int v = 42;
    return v == 42;
}

int main(void) {
    return skynet_vector_pass() ? 0 : 1;
}
