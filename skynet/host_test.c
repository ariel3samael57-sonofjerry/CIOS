#include "boot.h"

int skynet_host_test_boot_checksum(void) {
    return boot_checksum() == BOOT_CHECKSUM_EXPECTED;
}
