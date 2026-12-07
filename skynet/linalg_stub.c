#include <stdint.h>

/* basic linear-algebra syscall stub for ENGRES */
void skynet_linalg_syscall_stub(uintptr_t op, uintptr_t a, uintptr_t b, uintptr_t c)
{
	(void)op; (void)a; (void)b; (void)c;
	/* stub: returns to caller, no libc */
}
