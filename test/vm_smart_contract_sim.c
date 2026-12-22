#include <stdint.h>
#include <stddef.h>

int vm_smart_contract_call_sim(uint64_t addr, const void *data, size_t len) {
    (void)addr; (void)data; (void)len;
    if (len == 0) return -1;
    return 0;
}
