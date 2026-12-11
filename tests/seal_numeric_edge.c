#include <stdio.h>
int main(void) {
    /* numeric literal edge cases for SEAL */
    long long v[] = {0, -0, 0x0, 0b0, 1LL<<63, 0x7fffffffffffffffLL};
    for (int i=0; i<6; i++) printf("%lld\n", v[i]);
    return 0;
}
