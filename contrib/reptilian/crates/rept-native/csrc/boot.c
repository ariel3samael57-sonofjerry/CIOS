/* Boot entry for Reptilian kernels.
 *
 * Called from the boot.S trampoline in 64-bit mode as
 * rept_boot_entry(mbi, magic), where mbi points at the multiboot info
 * structure and magic must be 0x2BADB002. Builds the Reptilian
 * MemoryMap from the multiboot memory map (falling back to mem_upper
 * when no map is provided), initializes the serial console and a
 * static heap, then calls kernel_main(&mmap). Never returns.
 *
 * Freestanding: no libc, only stdint/stddef.
 */
#include <stdint.h>
#include <stddef.h>

extern void rept_serial_init(void);
extern void rept_serial_print_str(const char *s, int64_t len);
extern void rept_heap_init(uint8_t *base, uint64_t size);
extern int64_t kernel_main(void *mmap);

/* C mirrors of the repr(C) MemoryMap / MemoryRegion in rept-elf. */
typedef struct {
    uint64_t base;
    uint64_t length;
    uint32_t kind;
    uint32_t _pad;
} ReptMemoryRegion;

typedef struct {
    ReptMemoryRegion *entries;
    uint64_t count;
} ReptMemoryMap;

#define MAX_REGIONS 128
static ReptMemoryRegion boot_regions[MAX_REGIONS];
static uint8_t boot_heap[65536];

/* Multiboot info structure (only the fields we read). */
typedef struct {
    uint32_t flags;
    uint32_t mem_lower;
    uint32_t mem_upper;
    uint32_t boot_device;
    uint32_t cmdline;
    uint32_t mods_count;
    uint32_t mods_addr;
    uint32_t syms[4];
    uint32_t mmap_length;
    uint32_t mmap_addr;
} MultibootInfo;

static void halt_forever(void) {
    for (;;) {
        __asm__ volatile("cli; hlt");
    }
}

void rept_boot_entry(uint32_t *mbi_ptr, uint32_t magic) {
    rept_serial_init();
    if (magic != 0x2BADB002) {
        rept_serial_print_str("bad multiboot magic", 19);
        halt_forever();
    }
    MultibootInfo *mbi = (MultibootInfo *)mbi_ptr;
    uint64_t count = 0;
    if ((mbi->flags & 0x40) != 0 && mbi->mmap_addr != 0) {
        /* Memory map present: entries are {u32 size, u64 base,
         * u64 length, u32 type}, each `size + 4` bytes long.
         * Multiboot types 1..5 line up with Reptilian kinds. */
        uint8_t *p = (uint8_t *)(uintptr_t)mbi->mmap_addr;
        uint8_t *end = p + mbi->mmap_length;
        while (p < end && count < MAX_REGIONS) {
            uint32_t size = *(uint32_t *)p;
            uint64_t base = *(uint64_t *)(p + 4);
            uint64_t length = *(uint64_t *)(p + 12);
            uint32_t type = *(uint32_t *)(p + 20);
            if (length > 0) {
                boot_regions[count].base = base;
                boot_regions[count].length = length;
                boot_regions[count].kind = (type >= 1 && type <= 5) ? type : 2;
                boot_regions[count]._pad = 0;
                count++;
            }
            p += size + 4;
        }
    } else if ((mbi->flags & 0x1) != 0) {
        /* No map: mem_upper is KiB of memory above 1 MiB. */
        boot_regions[0].base = 0x100000;
        boot_regions[0].length = (uint64_t)mbi->mem_upper * 1024;
        boot_regions[0].kind = 1;
        boot_regions[0]._pad = 0;
        count = 1;
    }
    ReptMemoryMap mmap = {boot_regions, count};
    rept_heap_init(boot_heap, sizeof(boot_heap));
    (void)kernel_main(&mmap);
    halt_forever();
}
