#include <stdint.h>

uint64_t cios_vm_gas_meter(uint64_t delta) {
	static uint64_t gas = 0;
	gas += delta;
	return gas;
}
