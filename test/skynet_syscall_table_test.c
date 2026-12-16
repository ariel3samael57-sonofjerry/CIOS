#include <assert.h>

extern void *skynet_syscall_table[];

int main(void) {
    assert(skynet_syscall_table[0] != 0);
    assert(skynet_syscall_table[1] != 0);
    return 0;
}
