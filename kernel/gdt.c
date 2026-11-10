#include "include/kernel.h"

extern uint64_t gdt64[];
extern uint8_t tss64[];
extern uint8_t tss_stack_top[];

void gdt_set_kernel_stack(uint64_t rsp0) {
    /* rsp0 at offset 4 in TSS */
    *(uint64_t *)(tss64 + 4) = rsp0;
}

void gdt_load_tss(void) {
    __asm__ volatile ("mov $0x28, %%ax; ltr %%ax" ::: "ax", "memory");
}

void gdt_init(void) {
    uint64_t base = (uint64_t)tss64;
    uint64_t limit = 103; /* sizeof tss - 1 */

    gdt64[5] = (limit & 0xFFFFULL)
             | ((base & 0xFFFFFFULL) << 16)
             | (0x89ULL << 40)
             | (((limit >> 16) & 0xFULL) << 48)
             | (((base >> 24) & 0xFFULL) << 56);
    gdt64[6] = (base >> 32) & 0xFFFFFFFFULL;

    *(uint64_t *)(tss64 + 4) = (uint64_t)tss_stack_top;

    /* Reload GDTR with full limit (already loaded from entry, but refresh) */
    struct __attribute__((packed)) { uint16_t l; uint64_t b; } gdtr = { 55, (uint64_t)gdt64 };
    __asm__ volatile ("lgdt %0" : : "m"(gdtr) : "memory");
}
