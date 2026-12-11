#include <stddef.h>
static void recon_cg_node(void (*f)(void)) { if (f) f(); }
static void leaf(void) {}
int recon_cg_test(void) {
    recon_cg_node(leaf);
    return 0;
}
