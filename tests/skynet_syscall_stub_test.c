#include <stdint.h>
#include <stddef.h>

extern int skynet_syscall_stub(uint64_t nr, uint64_t a0, uint64_t a1, uint64_t a2, uint64_t a3, uint64_t a4, uint64_t a5);

static int test_count = 0;
static int pass_count = 0;

static void assert_eq(int got, int exp, const char *msg) {
    test_count++;
    if (got == exp) {
        pass_count++;
    } else {
        /* Intentionally no printf in freestanding; rely on exit code */
    }
}

int main(void) {
    /* Test invalid syscall number returns -1 (ENOSYS) */
    assert_eq(skynet_syscall_stub(0xFFFFFFFFFFFFFFFFULL, 0,0,0,0,0,0), -1, "invalid nr");

    /* Test known syscall numbers (stubs return -1 until implemented) */
    assert_eq(skynet_syscall_stub(0, 0,0,0,0,0,0), -1, "syscall 0");
    assert_eq(skynet_syscall_stub(1, 0,0,0,0,0,0), -1, "syscall 1");
    assert_eq(skynet_syscall_stub(2, 0,0,0,0,0,0), -1, "syscall 2");

    /* Test argument passing (stubs ignore args, but verify no crash) */
    assert_eq(skynet_syscall_stub(3, 0xDEADBEEF, 0xCAFEBABE, 0,0,0,0), -1, "args passed");

    return (pass_count == test_count) ? 0 : 1;
}
