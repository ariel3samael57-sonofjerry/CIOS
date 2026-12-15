#include <stdio.h>

int main(void) {
    /* boot config parser unit test extracted to host */
    if (parse_boot_config(NULL) != 0) return 1;
    printf("boot_config_parser_test: OK\n");
    return 0;
}
