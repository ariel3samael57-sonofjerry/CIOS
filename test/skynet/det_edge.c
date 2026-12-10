#include "skynet.h"

int main(void) {
    /* 0x0 det */
    if (skynet_det(NULL, 0) != 1) return 1;
    /* 1x1 zero */
    int m1[1] = {0};
    if (skynet_det(m1, 1) != 0) return 1;
    return 0;
}
