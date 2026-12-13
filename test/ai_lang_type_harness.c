#include <stdbool.h>
static bool type_check_basic(int x) { return x > 0; }
int main(void) {
    if (!type_check_basic(1)) return 1;
    if (type_check_basic(0)) return 1;
    return 0;
}
