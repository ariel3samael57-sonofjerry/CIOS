#include <stdint.h>

struct netlist_vec {
    const char *name;
    uint32_t gates;
};

static const struct netlist_vec skynet_vectors[] = {
    {"and2", 1},
    {"mux4", 4},
    {0, 0}
};
