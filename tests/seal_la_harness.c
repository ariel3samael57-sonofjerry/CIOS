#include <stdint.h>
int seal_la_test(void) {
    int32_t m[4] = {1,0,0,1};
    return m[0] + m[3];
}
