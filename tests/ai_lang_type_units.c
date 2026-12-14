#include <stdbool.h>

static bool test_ai_type_unit(void) {
    int t = 1;
    return t == 1;
}

int main(void) {
    if (!test_ai_type_unit())
        return 1;
    return 0;
}
