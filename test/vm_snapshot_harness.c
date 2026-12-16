#include <stdint.h>

struct vm_state {
    uint64_t pc;
    uint64_t mem[16];
};

static int snapshot_eq(const struct vm_state *a, const struct vm_state *b) {
    if (a->pc != b->pc) return 0;
    for (int i = 0; i < 16; i++)
        if (a->mem[i] != b->mem[i]) return 0;
    return 1;
}

int main(void) {
    struct vm_state s1 = {0}, s2 = {0};
    s2.pc = 1;
    return snapshot_eq(&s1, &s2) ? 1 : 0;
}
