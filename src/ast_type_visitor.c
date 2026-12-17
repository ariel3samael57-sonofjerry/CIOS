#include "ast.h"

void visit_type_annotation(ASTNode *node, Visitor *v) {
    if (!node || !v) return;
    if (node->kind == AST_TYPE_ANNOT) {
        v->on_type(node);
    }
    visit_children(node, v);
}
