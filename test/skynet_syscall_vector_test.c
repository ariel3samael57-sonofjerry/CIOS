#include <stddef.h>
#include <assert.h>

extern void (*skynet_syscall_table[])(void);

static void test_vector_not_null(void) {
    assert(skynet_syscall_table != NULL);
    assert(skynet_syscall_table[0] != NULL);
}

int main(void) {
    test_vector_not_null();
    return 0;
}
