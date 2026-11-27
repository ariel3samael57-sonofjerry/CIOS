#include "include/elf.h"
#include "include/proc.h"
#include "include/vfs.h"
#include "include/arch_hal.h"

#if defined(__x86_64__) || defined(__amd64__)
#include "include/kernel.h"
#define EWRITE(s) console_write(s)
#define EWRITE_HEX(v) console_write_hex(v)
#define EWRITE_DEC(v) console_write_dec(v)
extern void enter_user_mode(uint64_t entry, uint64_t user_stack);
#elif defined(__aarch64__)
#define EWRITE(s) arch_write(s)
#define EWRITE_HEX(v) ewrite_hex_a64(v)
#define EWRITE_DEC(v) ewrite_dec_a64(v)
static void ewrite_hex_a64(uint64_t v) {
    const char *h = "0123456789abcdef";
    char b[19]; b[0]='0'; b[1]='x';
    for (int i = 0; i < 16; i++) b[2+i] = h[(v >> (60 - i*4)) & 0xf];
    b[18] = 0; arch_write(b);
}
static void ewrite_dec_a64(uint64_t v) {
    char buf[24]; int i = 0;
    if (!v) { arch_write("0"); return; }
    while (v) { buf[i++] = '0' + (v % 10); v /= 10; }
    while (i--) { char c[2] = { buf[i], 0 }; arch_write(c); }
}
extern void enter_user_el0(uint64_t entry, uint64_t user_stack);
#else
#define EWRITE(s) arch_write(s)
static void ewrite_hex(uint64_t v) {
    const char *h = "0123456789abcdef";
    char b[19]; b[0]='0'; b[1]='x';
    for (int i = 0; i < 16; i++) b[2+i] = h[(v >> (60 - i*4)) & 0xf];
    b[18] = 0; arch_write(b);
}
#define EWRITE_HEX(v) ewrite_hex(v)
static void ewrite_dec(uint64_t v) {
    char buf[24]; int i = 0;
    if (!v) { arch_write("0"); return; }
    while (v) { buf[i++] = '0' + (v % 10); v /= 10; }
    while (i--) { char c[2] = { buf[i], 0 }; arch_write(c); }
}
#define EWRITE_DEC(v) ewrite_dec(v)
#endif

/* User load window — identity-mapped with U bit (see user.c) */
#define USER_BASE       0x02000000ULL
#define USER_LIMIT      0x02400000ULL   /* 4 MiB window */
#define USER_STACK_BASE 0x02300000ULL
#define USER_STACK_SIZE 0x00010000ULL   /* 64 KiB */

#if defined(__aarch64__)
/* QEMU virt RAM is not at 0x02000000 — stage ELF into kernel arena */
static uint8_t a64_user_arena[256 * 1024] __attribute__((aligned(16)));
static uint8_t a64_user_stack[8192] __attribute__((aligned(16)));
#define A64_ARENA_SIZE (256 * 1024)
#endif

static void mem_zero(uint8_t *p, uint64_t n) {
    for (uint64_t i = 0; i < n; i++) p[i] = 0;
}

static void mem_copy(uint8_t *d, const uint8_t *s, uint64_t n) {
    for (uint64_t i = 0; i < n; i++) d[i] = s[i];
}

int elf_validate_header(const uint8_t *image, uint32_t size) {
    if (!image || size < sizeof(struct elf64_ehdr)) {
        EWRITE("elf: too small\n");
        return -1;
    }

    const struct elf64_ehdr *eh = (const struct elf64_ehdr *)image;
    if (eh->e_ident[0] != ELFMAG0 || eh->e_ident[1] != ELFMAG1 ||
        eh->e_ident[2] != ELFMAG2 || eh->e_ident[3] != ELFMAG3) {
        EWRITE("elf: bad magic\n");
        return -1;
    }
    if (eh->e_ident[4] != ELFCLASS64 || eh->e_ident[5] != ELFDATA2LSB) {
        EWRITE("elf: not ELF64 LE\n");
        return -1;
    }
    if (eh->e_type != ET_EXEC && eh->e_type != ET_DYN) {
        EWRITE("elf: not EXEC/DYN\n");
        return -1;
    }
#if defined(__x86_64__) || defined(__amd64__)
    if (eh->e_machine != EM_X86_64) {
        EWRITE("elf: not x86_64\n");
        return -1;
    }
#elif defined(__aarch64__)
    if (eh->e_machine != EM_AARCH64) {
        EWRITE("elf: not aarch64\n");
        return -1;
    }

    // Check for overlapping/oversized PT_LOAD segments
    for (uint16_t i = 0; i < eh->e_phnum; i++) {
        const struct elf64_phdr *ph1 = (const struct elf64_phdr *)(image + eh->e_phoff + (uint64_t)i * eh->e_phentsize);
        if (ph1->p_type != PT_LOAD)
            continue;
        if (ph1->p_memsz == 0)
            continue;
        for (uint16_t j = i + 1; j < eh->e_phnum; j++) {
            const struct elf64_phdr *ph2 = (const struct elf64_phdr *)(image + eh->e_phoff + (uint64_t)j * eh->e_phentsize);
            if (ph2->p_type != PT_LOAD)
                continue;
            if (ph2->p_memsz == 0)
                continue;
            if ((ph1->p_vaddr <= ph2->p_vaddr && ph1->p_vaddr + ph1->p_memsz > ph2->p_vaddr) ||
                (ph2->p_vaddr <= ph1->p_vaddr && ph2->p_vaddr + ph2->p_memsz > ph1->p_vaddr)) {
                EWRITE("elf: overlapping/oversized PT_LOAD segments\n");
                return -1;
            }
        }
    }
#endif
    return 0;
}

uint64_t elf_load(const uint8_t *image, uint32_t size, uint64_t *stack_top) {
    if (!image || size < sizeof(struct elf64_ehdr)) {
        EWRITE("elf: too small\n");
        return 0;
    }

    const struct elf64_ehdr *eh = (const struct elf64_ehdr *)image;
    if (eh->e_ident[0] != ELFMAG0 || eh->e_ident[1] != ELFMAG1 ||
        eh->e_ident[2] != ELFMAG2 || eh->e_ident[3] != ELFMAG3) {
        EWRITE("elf: bad magic\n");
        return 0;
    }
    if (eh->e_ident[4] != ELFCLASS64 || eh->e_ident[5] != ELFDATA2LSB) {
        EWRITE("elf: not ELF64 LE\n");
        return 0;
    }
    if (eh->e_type != ET_EXEC && eh->e_type != ET_DYN) {
        EWRITE("elf: not EXEC/DYN\n");
        return 0;
    }
#if defined(__x86_64__) || defined(__amd64__)
    if (eh->e_machine != EM_X86_64) {
        EWRITE("elf: not x86_64\n");
        return 0;
    }
#elif defined(__aarch64__)
/* no kernel.h */
    if (eh->e_machine != EM_AARCH64) {
        EWRITE("elf: not aarch64\n");
        return 0;
    }
#endif
    if (eh->e_phoff == 0 || eh->e_phnum == 0) {
        EWRITE("elf: no program headers\n");
        return 0;
    }
    if (eh->e_phoff + (uint64_t)eh->e_phnum * eh->e_phentsize > size) {
        EWRITE("elf: phdrs out of range\n");
        return 0;
    }

#if defined(__aarch64__)
    mem_zero(a64_user_arena, A64_ARENA_SIZE);
#else
    /* Clear user window */
    mem_zero((uint8_t *)(uintptr_t)USER_BASE, USER_LIMIT - USER_BASE);
#endif

    for (uint16_t i = 0; i < eh->e_phnum; i++) {
        const struct elf64_phdr *ph =
            (const struct elf64_phdr *)(image + eh->e_phoff +
                                       (uint64_t)i * eh->e_phentsize);
        if (ph->p_type != PT_LOAD)
            continue;
        if (ph->p_memsz == 0)
            continue;

        uint64_t vaddr = ph->p_vaddr;
        /* Accept both linked-at-USER_BASE and linked-at-0 (reloc to USER_BASE) */
        if (vaddr < USER_BASE)
            vaddr += USER_BASE;

        if (vaddr < USER_BASE || vaddr + ph->p_memsz > USER_LIMIT) {
            EWRITE("elf: segment out of user window\n");
            return 0;
        }
        if (ph->p_offset + ph->p_filesz > size) {
            EWRITE("elf: segment past image end\n");
            return 0;
        }

#if defined(__aarch64__)
        uint64_t off = vaddr - USER_BASE;
        if (off + ph->p_memsz > A64_ARENA_SIZE) {
            EWRITE("elf: segment too large for a64 arena\n");
            return 0;
        }
        uint8_t *dst = a64_user_arena + off;
#else
        uint8_t *dst = (uint8_t *)(uintptr_t)vaddr;
#endif
        mem_zero(dst, ph->p_memsz);
        if (ph->p_filesz)
            mem_copy(dst, image + ph->p_offset, ph->p_filesz);
    }

    uint64_t entry = eh->e_entry;
    if (entry < USER_BASE)
        entry += USER_BASE;
#if defined(__aarch64__)
    entry = (uint64_t)a64_user_arena + (entry - USER_BASE);
    if (stack_top)
        *stack_top = (uint64_t)&a64_user_stack[sizeof(a64_user_stack)];
#else
    if (stack_top)
        *stack_top = USER_STACK_BASE + USER_STACK_SIZE;
#endif

    EWRITE("elf: loaded entry=");
    EWRITE_HEX(entry);
    EWRITE("\n");
    return entry;
}


/* Build argc/argv on the user stack. Returns new stack pointer.
 * args is optional space-separated extra arguments (may be NULL).
 * Layout: argc at [sp], argv[0]..argv[n] pointers, NULL. */
static uint64_t setup_argv(uint64_t stack_top, const char *path, const char *args) {
    if (!path) path = "unknown";
    /* Collect up to 8 argv strings into a temporary buffer */
    char tmp[512];
    int tlen = 0;
    const char *src = path;
    while (*src && tlen < 500) tmp[tlen++] = *src++;
    if (args && *args) {
        tmp[tlen++] = ' ';
        while (*args && tlen < 510) tmp[tlen++] = *args++;
    }
    tmp[tlen] = 0;

    /* Split into argv pointers (pointing into tmp, then copy strings onto stack) */
    const char *parts[8];
    int argc = 0;
    int i = 0;
    while (i < tlen && argc < 8) {
        while (tmp[i] == ' ') i++;
        if (i >= tlen) break;
        parts[argc++] = &tmp[i];
        while (i < tlen && tmp[i] != ' ') i++;
        if (i < tlen) tmp[i++] = 0;
    }

    /* Place strings just below stack_top */
    uint64_t str_base = stack_top - 1024;
    uint64_t cur = str_base;
    uint64_t argv_addrs[8];
    for (int a = 0; a < argc; a++) {
        argv_addrs[a] = cur;
        const char *s = parts[a];
        while (*s) {
            *(uint8_t *)(uintptr_t)cur = (uint8_t)*s++;
            cur++;
        }
        *(uint8_t *)(uintptr_t)cur = 0;
        cur++;
    }

    /* argc + argv pointers + NULL, aligned */
    uint64_t *sp = (uint64_t *)(uintptr_t)((cur + 16) & ~0xFULL);
    /* grow down: we want the vector just below the strings, but simpler to put it at a fixed lower address */
    sp = (uint64_t *)(uintptr_t)((str_base - 128) & ~0xFULL);
    sp[0] = (uint64_t)argc;
    for (int a = 0; a < argc; a++)
        sp[1 + a] = argv_addrs[a];
    sp[1 + argc] = 0;
    return (uint64_t)(uintptr_t)sp;
}


int proc_exec_args(const char *path, const char *args); /* Phase AF */
int proc_exec(const char *path) {
    return proc_exec_args(path, 0);
}

int proc_exec_args(const char *path, const char *args) {
#if !defined(__x86_64__) && !defined(__amd64__) && !defined(__aarch64__)
    (void)path;
    EWRITE("exec: unsupported arch\n");
    return -1;
#else
    static uint8_t img[131072];
    int n = vfs_read_raw(path, img, (int)sizeof(img));
    if (n < 0) {
        EWRITE("exec: cannot read ");
        EWRITE(path ? path : "?");
        EWRITE("\n");
        return -1;
    }

    struct proc *pr = proc_current();
    if (!pr) {
        EWRITE("exec: no current proc\n");
        return -1;
    }

    EWRITE("exec: replace pid=");
    EWRITE_DEC((uint64_t)pr->pid);
    EWRITE(" image=");
    EWRITE(path);
    EWRITE(" size=");
    EWRITE_DEC((uint64_t)(uint32_t)n);
    EWRITE("\n");

#if defined(__x86_64__) || defined(__amd64__)
    /* U-bits on user window */
    extern uint64_t pml4_boot[512];
    extern uint64_t pdpt_boot[512];
    extern uint64_t pd_boot[512];
    pml4_boot[0] |= (1ULL << 2);
    pdpt_boot[0] |= (1ULL << 2);
    for (uint64_t va = USER_BASE; va < USER_LIMIT; va += (2ULL * 1024 * 1024)) {
        unsigned idx = (unsigned)(va >> 21) & 0x1FF;
        pd_boot[idx] |= (1ULL << 2);
    }
    __asm__ volatile ("mov %%cr3, %%rax; mov %%rax, %%cr3" ::: "rax", "memory");
#endif

    uint64_t stack = 0;
    uint64_t entry = elf_load(img, (uint32_t)n, &stack);
    if (!entry)
        return -1;

#if defined(__x86_64__) || defined(__amd64__)
    stack = setup_argv(stack, path, args);
#endif

    {
        int i = 0;
        const char *nm = path;
        while (*nm == '/') nm++;
        while (nm[i] && i < PROC_NAME_LEN - 1) {
            pr->name[i] = nm[i];
            i++;
        }
        pr->name[i] = 0;
    }
    pr->user_entry = entry;
    pr->user_stack = stack;
    pr->state = PROC_RUNNING;
    pr->pending_sig = 0;

#if defined(__x86_64__) || defined(__amd64__)
    if (!pr->cr3) {
        uint64_t as = vmm_create_user_as();
        if (as)
            proc_set_cr3(pr, as);
    }
    if (pr->cr3)
        vmm_set_cr3(pr->cr3);
    vmm_user_window_init(pr->cr3);
#endif

    EWRITE("exec: enter user entry=");
    EWRITE_HEX(entry);
    EWRITE("\n");
    proc_mark_user_enter();
#if defined(__x86_64__) || defined(__amd64__)
    enter_user_mode(entry, stack);
#elif defined(__aarch64__)
/* no kernel.h */
    enter_user_el0(entry, stack);
#endif
    proc_mark_user_leave();
    return 0;
#endif
}


int elf_exec(const char *path) {
#if !defined(__x86_64__) && !defined(__amd64__) && !defined(__aarch64__)
    (void)path;
    EWRITE("elf: exec unsupported on this arch\n");
    return -1;
#else
    /* Prefer replacing current process; if we are init, spawn then switch */
    struct proc *cur = proc_current();
    if (cur && cur->pid != 1) {
        return proc_exec(path);
    }
    /* From shell (pid 1): spawn child-like slot then exec as that pid */
    int pid = proc_spawn(path ? path : "elf");
    if (pid < 0)
        return -1;
    struct proc *pr = proc_find(pid);
    if (!pr)
        return -1;
    int saved = proc_getpid();
    pr->state = PROC_RUNNING;
    proc_set_current(pid);
    proc_set_fg(pid);
    int r = proc_exec(path);
    /* If returned, exec failed */
    proc_set_current(saved);
    proc_set_fg(saved);
    return r;
#endif
}
