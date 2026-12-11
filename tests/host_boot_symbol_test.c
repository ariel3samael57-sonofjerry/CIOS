#include <stdio.h>
int main(void) {
    extern char __boot_sym_start[];
    if (__boot_sym_start[0] == 0) return 1;
    printf("symtab ok\n");
    return 0;
}
