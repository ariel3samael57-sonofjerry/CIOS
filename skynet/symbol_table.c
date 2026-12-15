#include <stdint.h>

struct sym { const char *name; int64_t val; };
static struct sym tab[16];
static int ntab;

int sym_add_num(const char *name, int64_t v) {
	if (ntab >= 16) return -1;
	tab[ntab].name = name; tab[ntab++].val = v; return 0;
}
/* basic symbol table for kernel bytecode */
typedef struct {
    const char *name;
    unsigned long addr;
} sym_entry;

static sym_entry table[32];
static int count;

int sym_add(const char *n, unsigned long a) {
    if (count >= 32) return -1;
    table[count].name = n;
    table[count].addr = a;
    count++;
    return 0;
}

unsigned long sym_lookup(const char *n) {
    for (int i = 0; i < count; i++)
        if (table[i].name == n) return table[i].addr;
    return 0;
}
