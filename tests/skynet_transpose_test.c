#include <assert.h>
#include "skynet/linalg.h"

static void test_transpose(void) {
    float m[2][3] = {{1,2,3},{4,5,6}};
    float t[3][2];
    skynet_transpose(m, t, 2, 3);
    assert(t[0][0] == 1 && t[0][1] == 4);
    assert(t[1][0] == 2 && t[1][1] == 5);
    assert(t[2][0] == 3 && t[2][1] == 6);
}

int main(void) {
    test_transpose();
    return 0;
}
