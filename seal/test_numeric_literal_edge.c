#include <stdbool.h>

bool test_numeric_edge(void) {
    /* edge: zero */
    if (parse_numeric("0") != 0) return false;
    /* edge: negative one */
    if (parse_numeric("-1") != -1) return false;
    return true;
}
