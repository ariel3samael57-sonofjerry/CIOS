extern void timer_entry(void);
static syscall_entry_t timer_syscall __attribute__((section(".syscall_table"))) = { .nr = 42, .fn = timer_entry };

