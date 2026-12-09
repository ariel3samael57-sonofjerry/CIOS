#include <assert.h>
int journal_syscall_stub_host(void);
int main(void) {
    assert(journal_syscall_stub_host() == 0);
    return 0;
}
