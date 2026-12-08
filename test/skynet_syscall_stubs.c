#include <stddef.h>
int skynet_syscall_stub(int nr, long a, long b) { return 0; }
int main(void) {
    if (skynet_syscall_stub(1,0,0) != 0) return 1;
    return 0;
}
