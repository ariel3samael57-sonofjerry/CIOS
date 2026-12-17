void ast_pretty_print(ASTNode *n, int d) {
    if (!n) return;
    for (int i=0; i<d; i++) putchar(' ');
    putchar(n->kind);
    putchar('\n');
    for (ASTNode *c=n->child; c; c=c->next)
        ast_pretty_print(c, d+1);
}
