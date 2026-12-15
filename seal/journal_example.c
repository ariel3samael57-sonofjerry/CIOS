// Journal syscall example for SEAL kernel.
// Demonstrates logging a message via the journal hook.

#include "seal.h"

// Writes a static message to the kernel journal.
void journal_example(void) {
    const char *msg = "SEAL journal example executed";
    // The seal_journal syscall writes the message to the kernel journal.
    // It returns 0 on success, negative error code on failure.
    int ret = seal_journal(msg);
    // In a real kernel, handle error if needed; here we ignore it.
    (void)ret;
}

