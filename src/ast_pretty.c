#include "ast.h"

void ast_pretty_print(const ast_node_t *n, int d) {
    if (!n) return;
    for (int i=0; i<d; i++) putchar(' ');
    puts(n->kind);
    for (ast_node_t *c = n->child; c; c = c->next)
        ast_pretty_print(c, d+1);
}
