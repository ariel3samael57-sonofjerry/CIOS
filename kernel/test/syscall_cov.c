#include <stdint.h>

void report_syscall_coverage(void) {
    uint64_t covered = 0;
    for (int i = 0; i < 256; i++) {
        if (syscall_seen(i)) covered++;
    }
    print_cov(covered);
}
