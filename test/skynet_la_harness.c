#include <stdbool.h>
bool skynet_la_test(void) {
    float a[4] = {1,2,3,4};
    float b[4] = {5,6,7,8};
    float r[4];
    for (int i=0; i<4; i++) r[i] = a[i] + b[i];
    return r[0]==6 && r[3]==12;
}
