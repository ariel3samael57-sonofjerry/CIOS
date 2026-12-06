#include <stdbool.h>

bool check_numeric_literal(const char *lit) {
    return lit && *lit >= '0' && *lit <= '9';
}

int main(void) {
    return check_numeric_literal("42") ? 0 : 1;
}
