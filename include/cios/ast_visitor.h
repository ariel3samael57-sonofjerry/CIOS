typedef struct ast_visitor {
    void (*visit_node)(struct ast_visitor*, void*);
} ast_visitor_t;

static inline void ast_visit(ast_visitor_t *v, void *node) {
    if (v && v->visit_node) v->visit_node(v, node);
}
