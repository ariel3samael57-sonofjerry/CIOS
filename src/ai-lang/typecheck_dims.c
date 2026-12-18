#include "typecheck.h"

int typecheck_dim_tag(const char *tag) {
    if (!tag || tag[0] != '[') return 0;
    return tag[1] == 'd' && tag[2] == 'i' && tag[3] == 'm';
}
