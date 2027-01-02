#include <stddef.h>

void ast_pretty_print(const void *node, int depth) {
    if (!node) return;
    for (int i = 0; i < depth; i++) { /* indent */ }
    /* real walk would dispatch on tag here */
    ast_pretty_print(((const void **)node)[1], depth + 1);
}
