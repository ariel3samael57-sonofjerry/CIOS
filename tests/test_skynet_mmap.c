/* Freestanding unit test harness for Skynet memory map parser */

typedef unsigned long size_t;
typedef unsigned long uint64_t;
typedef unsigned int uint32_t;

#define MMAP_ENTRY_VALID 1
#define MMAP_ENTRY_RESERVED 2

struct skynet_mmap_entry {
    uint64_t base;
    uint64_t length;
    uint32_t type;
};

static int parse_skynet_mmap(const uint64_t *raw, size_t count, struct skynet_mmap_entry *out, size_t max_out) {
    size_t out_idx = 0;
    for (size_t i = 0; i + 2 < count && out_idx < max_out; i += 3) {
        out[out_idx].base = raw[i];
        out[out_idx].length = raw[i + 1];
        out[out_idx].type = (uint32_t)raw[i + 2];
        out_idx++;
    }
    return (int)out_idx;
}

int main(void) {
    const uint64_t test_raw[] = {
        0x100000, 0x200000, MMAP_ENTRY_VALID,
        0x300000, 0x080000, MMAP_ENTRY_RESERVED
    };
    struct skynet_mmap_entry entries[4];

    int parsed = parse_skynet_mmap(test_raw, 6, entries, 4);
    if (parsed != 2) {
        return 1;
    }
    if (entries[0].base != 0x100000 || entries[0].length != 0x200000 || entries[0].type != MMAP_ENTRY_VALID) {
        return 2;
    }
    if (entries[1].base != 0x300000 || entries[1].length != 0x080000 || entries[1].type != MMAP_ENTRY_RESERVED) {
        return 3;
    }

    return 0;
}
void _start(void) {
}
