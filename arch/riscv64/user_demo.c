#include <stdint.h>
#include "../../kernel/include/arch_hal.h"
#include "../../kernel/include/proc.h"

extern void enter_user_u(uint64_t entry, uint64_t user_sp);
extern char user_hello_u[];

static uint8_t user_stack[8192] __attribute__((aligned(16)));

void riscv64_user_demo(void) {
    arch_write("U-mode: entering user_hello...\n");
    proc_mark_user_enter();
    enter_user_u((uint64_t)user_hello_u,
                 (uint64_t)&user_stack[sizeof(user_stack)]);
    proc_mark_user_leave();
    arch_write("U-mode: returned to S-mode (user exited)\n");
}
