#include <stdint.h>

/* kernel syscall stub for journal in Skynet (paper only) */
int32_t sys_journal(uint32_t op, uint64_t arg) {
    (void)op; (void)arg;
    return 0;
}
