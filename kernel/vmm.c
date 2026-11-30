#include "include/kernel.h"

#define PAGE_SIZE       4096ULL
#define PAGE_2M         (2ULL * 1024 * 1024)
#define PTE_P           (1ULL << 0)
#define PTE_W           (1ULL << 1)
#define PTE_U           (1ULL << 2)
#define PTE_COW         (1ULL << 9)  /* software: copy-on-write */
#define PTE_PS          (1ULL << 7)
#define PTE_NX          (1ULL << 63)
#define PTE_ADDR_MASK   0x000FFFFFFFFFF000ULL
#define PTE_2M_MASK     0x000FFFFFFFE00000ULL

typedef uint64_t pte_t;

/* Private copy of the user-window tables for a new address space. */
static int vmm_privatise_user_window(pte_t *npml4, uint64_t src_pml4_phys);

static pte_t *pml4;
static uint64_t hhdm_offset;
static int vmm_ready;

static inline pte_t *phys_to_virt(uint64_t p) {
    return (pte_t *)(p + hhdm_offset);
}

static inline uint64_t virt_to_phys(void *v) {
    return (uint64_t)v - hhdm_offset;
}

/* The global kernel page table is only reachable with the kernel CR3
 * active; user CR3s do not map its tables. Switch to the kernel CR3
 * while manipulating the global table, then restore the caller's CR3.
 * Skipped while the VMM is still initialising (the boot CR3
 * identity-maps everything, so the table is reachable as-is). */
static uint64_t vmm_enter_kernel_as(void) {
    uint64_t cur;
    __asm__ volatile ("mov %%cr3, %0" : "=r"(cur));
    if (!pml4) {
        /* vmm_init() never runs: the kernel boots on pml4_boot and
         * never switches away, so the static pml4 stays 0 and every
         * global-pml4 helper faults. Bind the VMM to the live boot
         * table (its address is the kernel CR3). */
        extern uint64_t pml4_boot[512];
        pml4 = (pte_t *)pml4_boot;
        vmm_ready = 1;
    }
    if (!vmm_ready)
        return cur;
    uint64_t kcr3 = virt_to_phys(pml4);
    if (cur != kcr3)
        __asm__ volatile ("mov %0, %%cr3" :: "r"(kcr3) : "memory");
    return cur;
}
static void vmm_leave_kernel_as(uint64_t saved) {
    uint64_t cur;
    __asm__ volatile ("mov %%cr3, %0" : "=r"(cur));
    if (cur != saved)
        __asm__ volatile ("mov %0, %%cr3" :: "r"(saved) : "memory");
}

static pte_t *alloc_table(void) {
    uint64_t frame = pmm_alloc_frame();
    if (!frame)
        kernel_panic("VMM: out of frames for page table");
    pte_t *t = phys_to_virt(frame);
    for (int i = 0; i < 512; i++)
        t[i] = 0;
    return t;
}

static pte_t *get_or_create(pte_t *table, unsigned idx, int create) {
    if (!(table[idx] & PTE_P)) {
        if (!create)
            return 0;
        pte_t *next = alloc_table();
        table[idx] = virt_to_phys(next) | PTE_P | PTE_W;
    }
    return phys_to_virt(table[idx] & PTE_ADDR_MASK);
}

int vmm_map_page(uint64_t virt, uint64_t phys, uint64_t flags) {
    if ((virt | phys) & (PAGE_SIZE - 1))
        return -1;
    uint64_t _saved_cr3 = vmm_enter_kernel_as();

    unsigned pml4_i = (virt >> 39) & 0x1FF;
    unsigned pdpt_i = (virt >> 30) & 0x1FF;
    unsigned pd_i   = (virt >> 21) & 0x1FF;
    unsigned pt_i   = (virt >> 12) & 0x1FF;

    pte_t *pdpt = get_or_create(pml4, pml4_i, 1);
    pte_t *pd   = get_or_create(pdpt, pdpt_i, 1);
    pte_t *pt   = get_or_create(pd,   pd_i,   1);

    pt[pt_i] = (phys & PTE_ADDR_MASK) | (flags & ~PTE_ADDR_MASK) | PTE_P;
    vmm_leave_kernel_as(_saved_cr3);
    return 0;
}

int vmm_map_2m(uint64_t virt, uint64_t phys, uint64_t flags) {
    if ((virt | phys) & (PAGE_2M - 1))
        return -1;
    uint64_t _saved_cr3 = vmm_enter_kernel_as();

    unsigned pml4_i = (virt >> 39) & 0x1FF;
    unsigned pdpt_i = (virt >> 30) & 0x1FF;
    unsigned pd_i   = (virt >> 21) & 0x1FF;

    pte_t *pdpt = get_or_create(pml4, pml4_i, 1);
    pte_t *pd   = get_or_create(pdpt, pdpt_i, 1);

    pd[pd_i] = (phys & PTE_2M_MASK) | (flags & ~PTE_ADDR_MASK) | PTE_P | PTE_PS;
    vmm_leave_kernel_as(_saved_cr3);
    return 0;
}

int vmm_unmap_page(uint64_t virt) {
    if (virt & (PAGE_SIZE - 1))
        return -1;
    uint64_t _saved_cr3 = vmm_enter_kernel_as();
    int rc = -1;

    unsigned pml4_i = (virt >> 39) & 0x1FF;
    unsigned pdpt_i = (virt >> 30) & 0x1FF;
    unsigned pd_i   = (virt >> 21) & 0x1FF;
    unsigned pt_i   = (virt >> 12) & 0x1FF;

    pte_t *pdpt = get_or_create(pml4, pml4_i, 0);
    if (pdpt) {
        pte_t *pd = get_or_create(pdpt, pdpt_i, 0);
        if (pd) {
            if (pd[pd_i] & PTE_PS) {
                pd[pd_i] = 0;
                __asm__ volatile ("invlpg (%0)" : : "r"(virt) : "memory");
                rc = 0;
            } else {
                pte_t *pt = get_or_create(pd, pd_i, 0);
                if (pt) {
                    pt[pt_i] = 0;
                    __asm__ volatile ("invlpg (%0)" : : "r"(virt) : "memory");
                    rc = 0;
                }
            }
        }
    }
    vmm_leave_kernel_as(_saved_cr3);
    return rc;
}

static uint64_t vmm_get_phys_as(uint64_t cr3, uint64_t va);
int vmm_split_2m_user_page(uint64_t cr3, uint64_t virt);

uint64_t vmm_get_phys(uint64_t virt) {
    /* Walk the CURRENT address space, not the global kernel
     * pml4: the global table's pages are not reachable under a
     * user CR3 (GPF in get_or_create), and callers (notably the
     * page-fault handler) mean the running address space. */
    return vmm_get_phys_as(vmm_get_cr3(), virt);
}

static void map_range_2m(uint64_t start, uint64_t end, uint64_t flags) {
    uint64_t a = start;
    while (a < end) {
        if ((a & (PAGE_2M - 1)) == 0 && a + PAGE_2M <= end) {
            vmm_map_2m(a, a, flags);
            a += PAGE_2M;
        } else {
            vmm_map_page(a, a, flags);
            a += PAGE_SIZE;
        }
    }
}

void vmm_init(void) {
    console_write("vmm in\n");
    hhdm_offset = 0;
    console_write("alloc\n"); { uint64_t f = pmm_alloc_frame(); console_write("frame="); console_write_hex(f); console_write("\n"); if (!f) kernel_panic("no frame"); pte_t *t = (pte_t *)f; console_write("zero\n"); for (int i = 0; i < 512; i++) t[i] = 0; pml4 = t; console_write("got pml4\n"); }

    uint64_t top = pmm_total_count() * PAGE_SIZE;
    if (top < 0x100000)
        top = 0x100000;

    map_range_2m(0, top, PTE_W);

    extern char _kernel_start[], _kernel_end[];
    uint64_t ks = (uint64_t)_kernel_start & ~(PAGE_SIZE - 1);
    uint64_t ke = ((uint64_t)_kernel_end + PAGE_SIZE - 1) & ~(PAGE_SIZE - 1);
    for (uint64_t a = ks; a < ke; a += PAGE_SIZE)
        vmm_map_page(a, a, PTE_W);

    uint64_t cr3 = virt_to_phys(pml4);
    __asm__ volatile ("mov %0, %%cr3" : : "r"(cr3) : "memory");
    vmm_ready = 1;
}

void vmm_report(void) {
    console_write("VMM: 4-level + 2MiB large pages (identity)\n");
    console_write("VMM: CR3=");
    uint64_t cr3;
    __asm__ volatile ("mov %%cr3, %0" : "=r"(cr3));
    console_write_hex(cr3);
    console_write("\n");
}

/* Kernel thread stacks with a guard page (job #11).
 *
 * Each thread gets a fixed slot in a dedicated arena at KSTACK_ARENA_BASE.
 * A slot is KSTACK_SIZE + PAGE_SIZE bytes: the lowest page is left UNMAPPED
 * (the guard), and the KSTACK_SIZE bytes above it are mapped as the stack.
 * The stack grows down from the top of the mapped region; overflowing past
 * the bottom of the mapped region touches the unmapped guard page and
 * faults, instead of silently corrupting whatever lies below.
 * Slots are mapped once and reused when a thread id is recycled (thread
 * stacks are never freed, matching the old kmalloc behaviour).
 * KSTACK_SIZE must equal STACK_SIZE in kernel/sched.c (16 KiB).
 */
#define KSTACK_ARENA_BASE  0x40000000ULL
#define KSTACK_SIZE        (16 * 1024)
#define KSTACK_SLOT        (KSTACK_SIZE + PAGE_SIZE)
#define KSTACK_MAX         32

static uint32_t kstack_mapped;  /* bit i set once slot i has been mapped */

uint64_t vmm_alloc_kstack(int slot) {
    if (slot < 0 || slot >= KSTACK_MAX)
        return 0;
    uint64_t slot_base = KSTACK_ARENA_BASE + (uint64_t)slot * KSTACK_SLOT;
    uint64_t stack_base = slot_base + PAGE_SIZE;  /* first mapped page; guard is below */
    if (kstack_mapped & (1u << slot))
        return stack_base;
    uint64_t mapped = 0;
    for (uint64_t off = 0; off < KSTACK_SIZE; off += PAGE_SIZE) {
        uint64_t frame = pmm_alloc_frame();
        if (!frame)
            break;
        if (vmm_map_page(stack_base + off, frame, VMM_WRITE) != 0) {
            pmm_free_frame(frame);
            break;
        }
        mapped += PAGE_SIZE;
    }
    if (mapped != KSTACK_SIZE) {
        /* Roll back the partial mapping. */
        for (uint64_t off = 0; off < mapped; off += PAGE_SIZE) {
            uint64_t f = vmm_get_phys(stack_base + off);
            vmm_unmap_page(stack_base + off);
            if (f)
                pmm_free_frame(f);
        }
        return 0;
    }
    kstack_mapped |= (1u << slot);
    return stack_base;
}

uint64_t vmm_get_cr3(void) {
    uint64_t c;
    __asm__ volatile ("mov %%cr3, %0" : "=r"(c));
    return c & ~0xFFFULL;
}

void vmm_set_cr3(uint64_t cr3) {
    __asm__ volatile ("mov %0, %%cr3" :: "r"(cr3 & ~0xFFFULL) : "memory");
}

/* Create a new address space: copy kernel PML4[0] sharing (identity low mem),
 * then rebuild user window mappings with U bit on private PD slots where possible.
 * Practical 0.25: clone PML4 entries (share lower tables) and set U on shared
 * user 2MiB PDEs — processes share user physical pages unless fork copies.
 */
uint64_t vmm_create_user_as(void) {
    uint64_t frame = pmm_alloc_frame();
    if (!frame)
        return 0;
    pte_t *np = (pte_t *)frame; /* identity map */
    pte_t *cur = (pte_t *)vmm_get_cr3();
    /* Prefer pml4_boot if that is active */
    extern uint64_t pml4_boot[512];
    if (vmm_get_cr3() == ((uint64_t)pml4_boot & ~0xFFFULL) || pml4 == 0)
        cur = (pte_t *)pml4_boot;
    else if (pml4)
        cur = pml4;

    for (int i = 0; i < 512; i++)
        np[i] = cur[i];

    /* Privatise the user-window tables so this address space's PTE
     * updates (COW, exec) do not leak into the process it was copied
     * from. OOM degrades to the old shared tables. */
    (void)vmm_privatise_user_window(np, (uint64_t)cur);

    /* Ensure user-accessible walk for low canonical space */
    if (np[0] & PTE_P)
        np[0] |= PTE_U;

    return frame;
}

void vmm_user_window_init(uint64_t cr3) {
    extern uint64_t pml4_boot[512];
    extern uint64_t pdpt_boot[512];
    extern uint64_t pd_boot[512];
    (void)cr3;
    /* Mark U at every level of the identity walk for the user window.
     * 0.25: still shared tables; isolation of *pages* comes when fork copies. */
    pml4_boot[0] |= PTE_U;
    pdpt_boot[0] |= PTE_U;
    for (uint64_t va = 0x02000000ULL; va < 0x02400000ULL; va += (2ULL * 1024 * 1024)) {
        unsigned idx = (unsigned)(va >> 21) & 0x1FF;
        pd_boot[idx] |= PTE_U | PTE_W | PTE_P;
    }
    vmm_set_cr3(vmm_get_cr3());
}

/* Walk/create tables under an arbitrary CR3 (identity-mapped frames). */
static pte_t *table_at(uint64_t phys) {
    return (pte_t *)phys; /* low identity */
}

int vmm_map_user_page(uint64_t cr3, uint64_t virt, uint64_t phys, uint64_t flags) {
    if ((virt | phys) & (PAGE_SIZE - 1))
        return -1;
    pte_t *root = table_at(cr3 & ~0xFFFULL);
    unsigned pml4_i = (virt >> 39) & 0x1FF;
    unsigned pdpt_i = (virt >> 30) & 0x1FF;
    unsigned pd_i   = (virt >> 21) & 0x1FF;
    unsigned pt_i   = (virt >> 12) & 0x1FF;

    if (!(root[pml4_i] & PTE_P)) {
        uint64_t f = pmm_alloc_frame();
        if (!f) return -1;
        pte_t *t = table_at(f);
        for (int i = 0; i < 512; i++) t[i] = 0;
        root[pml4_i] = f | PTE_P | PTE_W | PTE_U;
    } else {
        root[pml4_i] |= PTE_U;
    }
    pte_t *pdpt = table_at(root[pml4_i] & PTE_ADDR_MASK);

    if (!(pdpt[pdpt_i] & PTE_P)) {
        uint64_t f = pmm_alloc_frame();
        if (!f) return -1;
        pte_t *t = table_at(f);
        for (int i = 0; i < 512; i++) t[i] = 0;
        pdpt[pdpt_i] = f | PTE_P | PTE_W | PTE_U;
    } else {
        pdpt[pdpt_i] |= PTE_U;
    }
    pte_t *pd = table_at(pdpt[pdpt_i] & PTE_ADDR_MASK);

    /* If large page, split it properly (preserving all 512 4K
     * mappings) instead of clearing it. Clearing destroys the other
     * mappings in the 2M region; in the clone path the parent and
     * child share this PD, so the clear corrupts both sides and the
     * child can end up with the wrong page (spawn_flag==0 -> fork
     * bomb). The user window is identity-mapped, so the splitter's
     * virt==phys assumption holds here. */
    if ((pd[pd_i] & PTE_P) && (pd[pd_i] & PTE_PS)) {
        if (vmm_split_2m_user_page(cr3, virt) != 0)
            return -1;
    }
    if (!(pd[pd_i] & PTE_P)) {
        uint64_t f = pmm_alloc_frame();
        if (!f) return -1;
        pte_t *t = table_at(f);
        for (int i = 0; i < 512; i++) t[i] = 0;
        pd[pd_i] = f | PTE_P | PTE_W | PTE_U;
    } else {
        pd[pd_i] |= PTE_U;
    }
    pte_t *pt = table_at(pd[pd_i] & PTE_ADDR_MASK);
    pt[pt_i] = (phys & PTE_ADDR_MASK) | (flags & ~PTE_ADDR_MASK) | PTE_P | PTE_U;
    return 0;
}

/* Split a 2M large page under an arbitrary CR3 into 4K pages.
 * The user window is mapped with 2M pages; sys_mmap needs 4K granularity
 * (the mmap arena shares a 2M block with the user stack, which must keep
 * working). Each 4K PTE inherits the large entry's flags (minus PS) and
 * identity-maps its own page. No-op when the page is already 4K mapped
 * (or the range is absent). Returns 0 on success, -1 on OOM. */
int vmm_split_2m_user_page(uint64_t cr3, uint64_t virt)
{
    if (virt & (PAGE_SIZE - 1))
        return -1;
    uint64_t base = virt & ~(PAGE_2M - 1);
    pte_t *root = table_at(cr3 & ~0xFFFULL);
    unsigned pml4_i = (virt >> 39) & 0x1FF;
    unsigned pdpt_i = (virt >> 30) & 0x1FF;
    unsigned pd_i   = (virt >> 21) & 0x1FF;

    if (!(root[pml4_i] & PTE_P))
        return 0;
    pte_t *pdpt = table_at(root[pml4_i] & PTE_ADDR_MASK);
    if (!(pdpt[pdpt_i] & PTE_P))
        return 0;
    pte_t *pd = table_at(pdpt[pdpt_i] & PTE_ADDR_MASK);
    pte_t entry = pd[pd_i];
    if (!(entry & PTE_P) || !(entry & PTE_PS))
        return 0; /* already 4K (or absent) */

    uint64_t f = pmm_alloc_frame();
    if (!f)
        return -1;
    pte_t *pt = table_at(f);
    uint64_t flags = entry & ~PTE_ADDR_MASK & ~PTE_PS;
    for (int i = 0; i < 512; i++)
        pt[i] = ((base + (uint64_t)i * PAGE_SIZE) & PTE_ADDR_MASK) | flags;
    pd[pd_i] = f | PTE_P | PTE_W | PTE_U;
    return 0;
}

/* N1: clone address space — private copies of USER_BASE..USER_LIMIT pages */
#define CLONE_USER_BASE  0x02000000ULL
#define CLONE_USER_LIMIT 0x02400000ULL

/* Walk PTE in a given CR3; return pointer to leaf PTE or 0 */
static pte_t *pte_walk(uint64_t cr3, uint64_t virt, int create) {
    pte_t *root = table_at(cr3 & ~0xFFFULL);
    unsigned pml4_i = (virt >> 39) & 0x1FF;
    unsigned pdpt_i = (virt >> 30) & 0x1FF;
    unsigned pd_i   = (virt >> 21) & 0x1FF;
    unsigned pt_i   = (virt >> 12) & 0x1FF;

    if (!(root[pml4_i] & PTE_P)) {
        if (!create) return 0;
        uint64_t f = pmm_alloc_frame();
        if (!f) return 0;
        pte_t *t = table_at(f);
        for (int i = 0; i < 512; i++) t[i] = 0;
        root[pml4_i] = f | PTE_P | PTE_W | PTE_U;
    }
    pte_t *pdpt = table_at(root[pml4_i] & PTE_ADDR_MASK);
    if (!(pdpt[pdpt_i] & PTE_P)) {
        if (!create) return 0;
        uint64_t f = pmm_alloc_frame();
        if (!f) return 0;
        pte_t *t = table_at(f);
        for (int i = 0; i < 512; i++) t[i] = 0;
        pdpt[pdpt_i] = f | PTE_P | PTE_W | PTE_U;
    }
    pte_t *pd = table_at(pdpt[pdpt_i] & PTE_ADDR_MASK);
    if ((pd[pd_i] & PTE_P) && (pd[pd_i] & PTE_PS)) {
        /* Split not supported for COW path — treat as present phys */
        return 0;
    }
    if (!(pd[pd_i] & PTE_P)) {
        if (!create) return 0;
        uint64_t f = pmm_alloc_frame();
        if (!f) return 0;
        pte_t *t = table_at(f);
        for (int i = 0; i < 512; i++) t[i] = 0;
        pd[pd_i] = f | PTE_P | PTE_W | PTE_U;
    }
    pte_t *pt = table_at(pd[pd_i] & PTE_ADDR_MASK);
    return &pt[pt_i];
}

/* Unmap one 4K user page under an arbitrary CR3. Returns the previous
 * PTE (0 if no 4K page was present) so the caller can free the frame.
 * Large (2M) pages are left alone — munmap only ever unmaps pages
 * sys_mmap created, which are 4K. Invalidates the TLB entry. */
uint64_t vmm_unmap_user_page(uint64_t cr3, uint64_t virt)
{
    if (virt & (PAGE_SIZE - 1))
        return 0;
    pte_t *pte = pte_walk(cr3, virt, 0);
    if (!pte || !(*pte & PTE_P))
        return 0;
    uint64_t old = *pte;
    *pte = 0;
    __asm__ volatile ("invlpg (%0)" :: "r"(virt) : "memory");
    return old;
}

/* P2 COW: share user pages R/O; copy on write-fault */

/* Walk the page table at cr3 (not the global pml4) and return the
 * physical address for va, or 0 if unmapped. The fork clone path
 * must walk the PARENT's table: vmm_get_phys() walks the global
 * kernel pml4, which does not hold the parent's user pages, and
 * dereferencing its PDPT under a user CR3 faults (GPF, RIP in
 * vmm_get_phys). table_at() is identity, valid because the parent's
 * table pages live in low memory, identity-mapped in its own table. */
static uint64_t vmm_get_phys_as(uint64_t cr3, uint64_t va) {
    unsigned pml4_i = (va >> 39) & 0x1FF;
    unsigned pdpt_i = (va >> 30) & 0x1FF;
    unsigned pd_i   = (va >> 21) & 0x1FF;
    unsigned pt_i   = (va >> 12) & 0x1FF;
    pte_t *root = table_at(cr3 & ~0xFFFULL);
    if (!(root[pml4_i] & PTE_P)) return 0;
    pte_t *pdpt = table_at(root[pml4_i] & PTE_ADDR_MASK);
    if (!(pdpt[pdpt_i] & PTE_P)) return 0;
    pte_t *pd = table_at(pdpt[pdpt_i] & PTE_ADDR_MASK);
    if ((pd[pd_i] & PTE_P) && (pd[pd_i] & PTE_PS))
        return (pd[pd_i] & PTE_2M_MASK) | (va & (PAGE_2M - 1));
    if (!(pd[pd_i] & PTE_P)) return 0;
    pte_t *pt = table_at(pd[pd_i] & PTE_ADDR_MASK);
    if (!(pt[pt_i] & PTE_P)) return 0;
    return (pt[pt_i] & PTE_ADDR_MASK) | (va & (PAGE_SIZE - 1));
}


/* Privatise the user-window page tables for a new address space.
 * `npml4` is the new PML4 (already filled by copying the source
 * PML4). `src_pml4_phys` is the source PML4's physical address.
 * The new PML4's entry 0 is repointed at a private copy of the source
 * PDPT; that PDPT's entry 0 is repointed at a private copy of the
 * source PD; and any PTs the source PD already points at for the
 * user window (0x02000000..0x02400000) are also copied privately.
 * All other entries are copied pointers, so the kernel tables stay
 * shared (correct -- kernel mappings are global). User-window
 * entries get P|W|U forced on, so the copy is usable even if
 * vmm_user_window_init has not yet marked the boot template.
 * Returns 0 on success, -1 on OOM. On OOM the tables are left in a
 * valid but partially-shared state (the caller keeps going; the
 * pre-existing shared behaviour is the fallback, just not isolated).
 * This is the fix for the exec/COW corruption: without private
 * tables, a child's COW fault or elf_load write updates a PTE in a
 * table shared with the parent, redirecting the parent's mappings
 * to the child's (zeroed) frames. */
/* Ensure the kstack arena's page-table chain exists in the kernel
 * PML4 (PDPT[1] -> PD -> PT for 0x40000000). The chain is created
 * lazily by the first vmm_alloc_kstack, which runs AFTER the first
 * user address spaces are created (proc_spawn snapshots the PDPT
 * before any thread exists). Without this, a privatised PDPT
 * snapshot has PDPT[1]==0, so no user CR3 can see the kstack arena
 * and thread_create faults writing a new thread's stack. The whole
 * arena fits in one 2M PD entry, so a single PT covers it. */
static void vmm_ensure_kstack_tables(void)
{
    uint64_t saved = vmm_enter_kernel_as();
    /* pml4 is the kernel PML4 (bound to pml4_boot by enter). */
    pte_t *pdpt = get_or_create(pml4, 0, 1);
    pte_t *pd = get_or_create(pdpt, 1, 1);
    (void)get_or_create(pd, 0, 1);
    vmm_leave_kernel_as(saved);
}

static int vmm_privatise_user_window(pte_t *npml4, uint64_t src_pml4_phys)
{
    /* Make sure the kstack arena chain exists in the live kernel
     * tables before snapshotting the PDPT (see above). */
    vmm_ensure_kstack_tables();

    pte_t *src_root = table_at(src_pml4_phys & ~0xFFFULL);
    uint64_t src_e0 = src_root[0];
    if (!(src_e0 & PTE_P))
        return 0; /* no user window in source */
    uint64_t src_pdpt_phys = src_e0 & PTE_ADDR_MASK;
    pte_t *src_pdpt = table_at(src_pdpt_phys);

    uint64_t pdpt_f = pmm_alloc_frame();
    if (!pdpt_f)
        return -1;
    pte_t *npdpt = table_at(pdpt_f);
    for (int i = 0; i < 512; i++)
        npdpt[i] = src_pdpt[i];
    /* Kernel low mappings (PDPT entries 1..511, incl. the kstack
     * arena at PDPT[1]) come from the LIVE pdpt_boot, not the
     * possibly-stale source snapshot: the source was copied before
     * the kstack PD existed, so its entries can be 0. */
    extern uint64_t pdpt_boot[512];
    for (int i = 1; i < 512; i++)
        npdpt[i] = pdpt_boot[i];

    uint64_t src_p0 = src_pdpt[0];
    npml4[0] = (pdpt_f & PTE_ADDR_MASK) |
               (src_e0 & ~PTE_ADDR_MASK) | PTE_P | PTE_W | PTE_U;
    if (!(src_p0 & PTE_P))
        return 0; /* PDPT has no PD; nothing more to copy */

    uint64_t src_pd_phys = src_p0 & PTE_ADDR_MASK;
    pte_t *src_pd = table_at(src_pd_phys);

    uint64_t pd_f = pmm_alloc_frame();
    if (!pd_f)
        return -1;
    pte_t *npd = table_at(pd_f);
    for (int i = 0; i < 512; i++)
        npd[i] = src_pd[i];

    npdpt[0] = (pd_f & PTE_ADDR_MASK) |
               (src_p0 & ~PTE_ADDR_MASK) | PTE_P | PTE_W | PTE_U;

    /* Copy any PTs the source PD already points at for the user
     * window. A 2M entry is copied as-is (the per-process split in
     * vmm_map_user_page creates a private PT when it is first
     * touched); a PT pointer gets a private copy of the whole PT. */
    for (uint64_t va = 0x02000000ULL; va < 0x02400000ULL; va += PAGE_2M) {
        unsigned idx = (unsigned)(va >> 21) & 0x1FF;
        uint64_t e = src_pd[idx];
        if (!(e & PTE_P))
            continue;
        if (e & PTE_PS) {
            npd[idx] = e | PTE_P | PTE_W | PTE_U;
            continue;
        }
        uint64_t src_pt_phys = e & PTE_ADDR_MASK;
        pte_t *src_pt = table_at(src_pt_phys);
        uint64_t pt_f = pmm_alloc_frame();
        if (!pt_f)
            return -1;
        pte_t *npt = table_at(pt_f);
        for (int i = 0; i < 512; i++)
            npt[i] = src_pt[i];
        npd[idx] = (pt_f & PTE_ADDR_MASK) |
                   (e & ~PTE_ADDR_MASK) | PTE_P | PTE_W | PTE_U;
    }
    return 0;
}

uint64_t vmm_clone_user_as(uint64_t parent_cr3) {
    uint64_t frame = pmm_alloc_frame();
    if (!frame) return 0;
    pte_t *np = table_at(frame);
    uint64_t pcr3 = parent_cr3 ? (parent_cr3 & ~0xFFFULL) : vmm_get_cr3();
    pte_t *pp = table_at(pcr3);
    for (int i = 0; i < 512; i++)
        np[i] = pp[i];
    /* Privatise the user-window tables before the COW page loop, so
     * the per-process splits and PTE updates below do not leak into
     * the parent's tables. OOM degrades to the old shared tables. */
    (void)vmm_privatise_user_window(np, pcr3);
    if (np[0] & PTE_P)
        np[0] |= PTE_U;

    for (uint64_t va = CLONE_USER_BASE; va < CLONE_USER_LIMIT; va += PAGE_SIZE) {
        uint64_t src_phys = vmm_get_phys_as(pcr3, va);
        if (!src_phys)
            src_phys = va; /* identity fallback */

        /* Map into child: present, user, COW, not writable */
        if (vmm_map_user_page(frame, va, src_phys, PTE_U | PTE_COW) != 0)
            break;
        /* Force COW bit and clear W on child PTE */
        pte_t *cpte = pte_walk(frame, va, 0);
        if (cpte && (*cpte & PTE_P)) {
            *cpte &= ~PTE_W;
            *cpte |= PTE_COW | PTE_U | PTE_P;
        }

        /* Mark parent page COW R/O when it has a 4K PTE we can edit */
        pte_t *ppte = pte_walk(pcr3, va, 0);
        if (ppte && (*ppte & PTE_P)) {
            *ppte &= ~PTE_W;
            *ppte |= PTE_COW | PTE_U | PTE_P;
        } else {
            /* Parent may still be on identity 2M — map parent side 4K COW overlay */
            if (vmm_map_user_page(pcr3, va, src_phys, PTE_U | PTE_COW) == 0) {
                pte_t *p2 = pte_walk(pcr3, va, 0);
                if (p2 && (*p2 & PTE_P)) {
                    *p2 &= ~PTE_W;
                    *p2 |= PTE_COW | PTE_U | PTE_P;
                }
            }
        }
    }
    /* TLB shootdown local */
    uint64_t root;
    __asm__ volatile ("mov %%cr3, %0" : "=r"(root));
    __asm__ volatile ("mov %0, %%cr3" :: "r"(root) : "memory");
    return frame;
}

/* Returns 1 if fault handled (COW), 0 otherwise */
int vmm_cow_fault(uint64_t cr2, uint64_t err) {
    /* Need present write fault (err bit0=1 present? bit1=write) */
    if (!(err & 0x2)) /* not a write */
        return 0;
    if (cr2 < CLONE_USER_BASE || cr2 >= CLONE_USER_LIMIT)
        return 0;

    uint64_t cr3 = vmm_get_cr3();
    uint64_t va = cr2 & ~0xFFFULL;
    pte_t *pte = pte_walk(cr3, va, 0);
    if (!pte || !(*pte & PTE_P))
        return 0;
    /* Only a page the fork path marked COW may be broken here.
     * The old guard (!COW && W) let a write fault on a genuinely
     * read-only, non-COW page fall through and silently remap it
     * writable -- defeating read-only protection. A non-COW page is
     * a real permission fault: leave it to the panic path. */
    if (!(*pte & PTE_COW))
        return 0;

    uint64_t old_phys = *pte & PTE_ADDR_MASK;
    /* NOTE: the old frame is intentionally not freed here. Without
     * PMM refcounts (job #83, not yet landed) the parent may still
     * share it; freeing it would corrupt the parent. The leak is the
     * known #89-pattern until #83 lands. */
    uint64_t nf = pmm_alloc_frame();
    if (!nf)
        return 0;
    volatile uint8_t *dst = (volatile uint8_t *)nf;
    volatile uint8_t *src = (volatile uint8_t *)old_phys;
    for (unsigned i = 0; i < (unsigned)PAGE_SIZE; i++)
        dst[i] = src[i];

    *pte = (nf & PTE_ADDR_MASK) | PTE_P | PTE_W | PTE_U;
    __asm__ volatile ("invlpg (%0)" :: "r"(va) : "memory");
    return 1;
}
