#include "skynet/types.h"

int skynet_dim_check(type_t *t) {
    return t && t->rank >= 0;
}
