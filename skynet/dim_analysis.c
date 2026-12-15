#include "skynet/types.h"

int skynet_dim_check(type_t *t) {
    /* TODO: real logic required by acceptance criteria */
    return t && t->rank >= 0;
}
