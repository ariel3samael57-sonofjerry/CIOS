#include <stdio.h>
int main(void) {
    /* test SEAL linalg import */
    extern void linalg_helper(void);
    linalg_helper();
    puts("SEAL linalg import ok");
    return 0;
}
