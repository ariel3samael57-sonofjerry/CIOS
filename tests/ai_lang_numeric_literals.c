#include <stdio.h>
int main(void) {
    /* test harness: AI lang numeric literal type inference */
    long long i = 42;
    double d = 3.14;
    unsigned long ul = 0xFF;
    printf("%lld %f %lu\n", i, d, ul);
    return 0;
}
