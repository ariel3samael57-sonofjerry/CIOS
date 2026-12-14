#include <stdio.h>
#include "../src/boot_config.h"

int main(void) {
    struct boot_cfg cfg;
    if (parse_boot_config("test.cfg", &cfg) != 0) return 1;
    if (cfg.kernel_base != 0x100000) return 1;
    puts("PASS");
    return 0;
}
