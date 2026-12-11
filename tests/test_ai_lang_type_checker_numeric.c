#include <stdio.h>

int main(void) {
    /* numeric literal type check harness */
    long long v = 42LL;
    if (v != 42) return 1;
    double d = 3.14;
    if (d < 3.0) return 2;
    printf("ok\n");
    return 0;
}
