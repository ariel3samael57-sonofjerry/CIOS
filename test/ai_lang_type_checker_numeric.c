#include <stdbool.h>
bool check_numeric_literal(const char *lit) {
    if (!lit || !*lit) return false;
    for (const char *p = lit; *p; ++p) {
        if (*p < '0' || *p > '9') return false;
    }
    return true;
}
int main(void) {
    return check_numeric_literal("123") ? 0 : 1;
}
int test_numeric_literals(void) {
    if (type_check_lit("42") != T_I32) return 1;
    if (type_check_lit("3.14") != T_F64) return 1;
    return 0;
}
#include <stdbool.h>

bool check_numeric_literal(const char *lit) {
    return lit && *lit >= '0' && *lit <= '9';
}

int main(void) {
    return check_numeric_literal("42") ? 0 : 1;
}
