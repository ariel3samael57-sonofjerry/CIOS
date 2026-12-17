#include <stdio.h>
int main(void) {
    void *p = (void*)0x1000;
    printf("memmap: %p\n", p);
    return 0;
}
