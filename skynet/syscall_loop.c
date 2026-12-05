#include "kernel.h"

void bytecode_interpreter_loop(void) {
    while (fetch_opcode()) {
        if (is_kernel_syscall())
            syscall_dispatch();
        else
            execute_bytecode();
    }
}
