#include "../memory_map_parser.h"
#include <assert.h>
int main(void) {
    struct mem_map m;
    assert(parse_mem_map_host(&m) == 0);
    assert(m.regions > 0);
    return 0;
}
