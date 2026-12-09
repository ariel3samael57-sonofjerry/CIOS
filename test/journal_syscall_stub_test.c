#include <assert.h>

extern int journal_syscall_stub(int op);

int main(void) {
    assert(journal_syscall_stub(0) == 0);
    return 0;
}
