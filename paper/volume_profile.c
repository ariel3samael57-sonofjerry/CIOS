#include "cios.h"

static node_t vp_nodes[4];

void paper_volume_profile_init(void) {
    for (int i = 0; i < 4; i++) {
        vp_nodes[i].type = NODE_VOLUME;
        vp_nodes[i].paper_only = 1;
        vp_nodes[i].id = 100 + i;
    }
}
