#include <assert.h>
#include <stdint.h>

struct boot_mmap { uint64_t base, len; };

static struct boot_mmap skynet_boot_mmap(void) {
    return (struct boot_mmap){0x1000, 0x2000};
}

int main(void) {
    struct boot_mmap m = skynet_boot_mmap();
    assert(m.base == 0x1000 && m.len == 0x2000);
    return 0;
}
