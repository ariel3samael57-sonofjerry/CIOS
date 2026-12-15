long sys_journal_experiment_log(unsigned long exp_id) {
	volatile long *jptr = (volatile long *)0xfee00000UL;
	*jptr = (long)exp_id;
	return *jptr;
}
void cios_journal_hook(const char *msg) {
    /* paper/testnet only; no mainnet, keys, live */
    if (msg && *msg) {
        /* syscall stub: write to journal fd 3 */
        __asm__ volatile("syscall" : : "D"(3), "S"(msg), "d"(0) : "rcx","r11");
    }
}
#include "kernel/include/journal.h"

void skynet_journal_hook(const char *msg) {
    journal_append(JOURNAL_SKynet, msg);
}
