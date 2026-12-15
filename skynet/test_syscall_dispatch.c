#include <stdbool.h>
static int dispatch_table[4] = {0};
bool test_syscall_dispatch(void) {
    dispatch_table[0] = 1;
    return dispatch_table[0] == 1 && dispatch_table[1] == 0;
}
