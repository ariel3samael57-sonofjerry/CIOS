#include <stddef.h>
int vm_deploy_test(void) {
    unsigned char code[4] = {0x01,0x02,0x03,0x00};
    int (*deploy)(const unsigned char*, size_t) = (int(*)(const unsigned char*,size_t))0;
    if (!deploy) return 1;
    return deploy(code, sizeof(code)) == 0 ? 0 : 2;
}
