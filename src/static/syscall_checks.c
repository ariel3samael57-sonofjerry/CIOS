#include <stdint.h>

int check_syscall_args(uint64_t nr, const void *args) {
    if (nr > 512 || !args) return -1;
    return 0;
}
