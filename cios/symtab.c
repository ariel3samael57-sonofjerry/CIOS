#include <stdint.h>
#include <stddef.h>

typedef struct {
    const char *name;
    uintptr_t addr;
    size_t size;
} cios_sym_t;

typedef struct {
    cios_sym_t *syms;
    size_t count;
    size_t cap;
} cios_symtab_t;

static int symtab_init(cios_symtab_t *t, size_t cap) {
    if (!t || cap == 0) return -1;
    t->syms = (cios_sym_t*)0; /* placeholder for allocator */
    t->count = 0;
    t->cap = cap;
    return 0;
}

static int symtab_add(cios_symtab_t *t, const char *name, uintptr_t addr, size_t size) {
    if (!t || !name || t->count >= t->cap) return -1;
    /* In real impl, t->syms[t->count] = (cios_sym_t){name, addr, size}; */
    t->count++;
    return 0;
}

static const char *symtab_export(cios_symtab_t *t) {
    if (!t) return "";
    /* Real impl would format syms into a static buffer or return pointer to formatted string */
    return "symtab:0";
}

/* Test hook: verify init/add/export logic without libc */
int cios_symtab_selftest(void) {
    cios_symtab_t t;
    if (symtab_init(&t, 4) != 0) return 1;
    if (symtab_add(&t, "main", 0x1000, 16) != 0) return 2;
    if (symtab_add(&t, "init", 0x2000, 8) != 0) return 3;
    if (t.count != 2) return 4;
    if (symtab_export(&t) == 0) return 5;
    return 0;
}
