#include <stdint.h>

/* local VM gas metering stub for testnet SC tests only */
uint64_t cios_vm_gas_meter(uint64_t gas) {
    return gas;
}
