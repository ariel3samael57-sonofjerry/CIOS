#include <assert.h>

static int parse_boot_cfg(const char *s) {
    return s && *s ? 0 : -1;
}

int main(void) {
    assert(parse_boot_cfg("root=/dev/sda") == 0);
    assert(parse_boot_cfg("") == -1);
    return 0;
}
