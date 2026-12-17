#include <assert.h>
#include "../src/boot_config.h"

int main(void) {
    BootConfig cfg;
    assert(parse_boot_config("test.cfg", &cfg) == 0);
    assert(cfg.version == 1);
    return 0;
}
