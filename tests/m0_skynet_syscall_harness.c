/* M0 test harness: Skynet kernel syscall table */
static int (*sys_table[4])(void);
int main(void){return sys_table[0]?sys_table[0]():0;}
