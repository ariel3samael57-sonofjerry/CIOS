#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint64_t phys_addr;
    uint64_t size;
    uint8_t  type;
} memmap_entry_t;

static const memmap_entry_t test_vectors[] = {
    { 0x0000000000000000ULL, 0x0000000000001000ULL, 1 },
    { 0x0000000000001000ULL, 0x0000000000000000ULL, 2 },
    { 0x0000000000010000ULL, 0x00000000000F0000ULL, 1 },
    { 0x0000000000100000ULL, 0x0000000000000000ULL, 2 },
    { 0x0000000000100000ULL, 0x0000000000000000ULL, 0 }
};

int memmap_loader_validate(const memmap_entry_t *entries, size_t count) {
    if (!entries || count == 0) return -1;
    if (entries[count - 1].type != 0) return -1;
    for (size_t i = 0; i < count - 1; i++) {
        if (entries[i].type == 0) return -1;
        if (entries[i].size == 0 && entries[i].type != 2) return -1;
        if (entries[i].phys_addr + entries[i].size < entries[i].phys_addr) return -1;
    }
    return 0;
}

int memmap_loader_get_usable_size(const memmap_entry_t *entries, size_t count) {
    if (memmap_loader_validate(entries, count) != 0) return -1;
    uint64_t total = 0;
    for (size_t i = 0; i < count - 1; i++) {
        if (entries[i].type == 1) {
            total += entries[i].size;
            if (total < entries[i].size) return -1;
        }
    }
    return (int)total;
}

int main(void) {
    if (memmap_loader_validate(test_vectors, sizeof(test_vectors)/sizeof(test_vectors[0])) != 0) return 1;
    if (memmap_loader_get_usable_size(test_vectors, sizeof(test_vectors)/sizeof(test_vectors[0])) != 0x00000000000F1000) return 1;
    if (memmap_loader_validate(NULL, 0) != -1) return 1;
    if (memmap_loader_get_usable_size(NULL, 0) != -1) return 1;
    return 0;
}
