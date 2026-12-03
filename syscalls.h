#ifndef SYSCALLS_H
#define SYSCALLS_H

void syscall_stub_init(void);
int syscall_stub_call(int syscall_number, ...);

#endif // SYSCALLS_H

