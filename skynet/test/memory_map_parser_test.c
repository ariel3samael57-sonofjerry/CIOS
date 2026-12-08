#include "skynet/parser.h"

int test_memory_map_parser(void) {
    struct memmap m;
    if (parse_memmap(&m, "test.map") != 0)
        return 1;
    return 0;
}
