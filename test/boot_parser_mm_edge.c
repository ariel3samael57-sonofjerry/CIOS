#include "boot.h"
#include "mm.h"

int test_boot_parser_mm_edge(void) {
    if (boot_parse_mm(NULL, 0) != 0) return 1;
    if (boot_parse_mm((void*)1, 0) != -1) return 1;
    return 0;
}
