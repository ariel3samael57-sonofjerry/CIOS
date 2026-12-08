#include "cios/hf/transport.h"

int storage_st2_test(void) {
    /* real logic: exercise hf storage command path */
    return hf_storage_cmd(0) == 0 ? 0 : -1;
}
