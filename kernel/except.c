#include "include/kernel.h"

/* Anonymous demand paging (queue job #81).
 *
 * The VMA registry (#78 header, #79 vma.c) is not wired into the build
 * yet -- kernel/vma.c is not in the Makefile C_SRCS and defines its own
 * local vma_t, incompatible with the header -- so the fault handler
 * cannot consult a VMA list. Until that is repaired, the anonymous-VMA
 * region is the user address area itself: the loaded-image window
 * (USER_BASE..USER_LIMIT, 0x02000000..0x02400000) plus the growth area
 * directly above it, up to 64 MiB. That covers the user stack, BSS, and
 * future anonymous heap/mmap pages. A fault is demand-paged only when
 * it is all of:
 *   - a not-present fault (err bit 0 clear),
 *   - in user mode (err bit 2 set; a supervisor fault here is a kernel
 *     bug and must still panic),
 *   - inside the anonymous region, and
 *   - the page is genuinely unmapped (vmm_get_phys() == 0).
 * Present-page faults (protection violations, including COW misses
 * already handled by vmm_cow_fault) and faults outside the region
 * still panic, exactly as before.
 */
#define ANON_FAULT_BASE  0x02000000ULL
#define ANON_FAULT_LIMIT 0x04000000ULL
#define ANON_PAGE_SIZE   4096ULL

/* Map one zero-filled page for an anonymous fault. Returns 1 if the
 * fault was handled, 0 otherwise. Uses the real vmm_map_user_page()
 * (kernel/vmm.c, declared in kernel/include/kernel.h) -- the
 * vmm_map_zero_page() the earlier model attempt called does not exist.
 */
static int anon_fault(uint64_t cr2, uint64_t err) {
    if (err & 0x1) /* present page: protection fault, not demand paging */
        return 0;
    if (!(err & 0x4)) /* supervisor fault: kernel bug, do not paper over */
        return 0;
    uint64_t va = cr2 & ~(ANON_PAGE_SIZE - 1);
    if (va < ANON_FAULT_BASE || va >= ANON_FAULT_LIMIT)
        return 0;
    if (vmm_get_phys(va) != 0) /* already mapped: not ours to fix */
        return 0;
    uint64_t frame = pmm_alloc_frame();
    if (!frame)
        return 0; /* out of memory: fall through to the panic path */
    volatile uint8_t *p = (volatile uint8_t *)(uintptr_t)frame;
    for (uint64_t i = 0; i < ANON_PAGE_SIZE; i++)
        p[i] = 0;
    if (vmm_map_user_page(vmm_get_cr3(), va, frame, VMM_WRITE | VMM_USER) != 0) {
        pmm_free_frame(frame);
        return 0;
    }
    __asm__ volatile ("invlpg (%0)" :: "r"(va) : "memory");
    return 1;
}

void exception_handler(uint64_t vector, uint64_t err, uint64_t rip, uint64_t cs) {
    if (vector == 14) {
        uint64_t cr2;
        __asm__ volatile ("mov %%cr2, %0" : "=r"(cr2));
        if (vmm_cow_fault(cr2, err))
            return;
        if (anon_fault(cr2, err))
            return;
    }
    console_write("\n*** EXCEPTION vec=");
    console_write_dec(vector);
    console_write(" err=");
    console_write_hex(err);
    console_write(" RIP=");
    console_write_hex(rip);
    console_write(" CS=");
    console_write_hex(cs);
    {
        uint64_t cr2;
        __asm__ volatile ("mov %%cr2, %0" : "=r"(cr2));
        console_write(" CR2=");
        console_write_hex(cr2);
        console_write("\n");
    }
    kernel_panic("unhandled exception");
    for (;;) __asm__ volatile ("cli; hlt");
}
