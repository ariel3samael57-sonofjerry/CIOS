/* C host that links against SEAL-exported symbols from libadd.o */
#include <stdio.h>
#include <stdint.h>

extern long long seal_add(long long a, long long b);
extern long long seal_mul(long long a, long long b);

int main(void) {
    printf("seal_add(20, 22) = %lld\n", seal_add(20, 22));
    printf("seal_mul(6, 7) = %lld\n", seal_mul(6, 7));
    return 0;
}
