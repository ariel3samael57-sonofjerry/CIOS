#include <stdio.h>

/* extracted syscall table for host unit test */
static const char *skynet_syscalls[] = {
	"read", "write", "open", "close", "mmap", NULL
};

int main(void) {
	for (int i = 0; skynet_syscalls[i]; i++)
		printf("%s\n", skynet_syscalls[i]);
	return 0;
}
