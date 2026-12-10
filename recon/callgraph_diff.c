#include <stddef.h>

/* paper-only static call-graph diff reporter */
int cios_callgraph_diff(const char *src_a, const char *src_b, size_t len) {
    (void)src_a; (void)src_b; (void)len;
    /* TODO: emit unified diff of call sites only */
    return 0;
}
