#include "skynet_host_harness.h"

int test_kernel_memory_map(void) {
    return kernel_memory_map_validate() == 0;
}
