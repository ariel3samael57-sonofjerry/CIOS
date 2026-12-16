#include <assert.h>
#include "../src/boot/config_parser.h"

int main(void) {
    struct boot_cfg cfg;
    assert(parse_boot_cfg("test.cfg", &cfg) == 0);
    assert(cfg.kernel_base == 0x100000);
    return 0;
}
