#include "ai_lang.h"

int constant_fold_pass(ASTNode *node) {
    if (!node) return 0;
    if (node->type == AST_BINOP && node->left->type == AST_CONST && node->right->type == AST_CONST) {
        node->type = AST_CONST;
        node->value = eval_const(node->op, node->left->value, node->right->value);
        return 1;
    }
    return constant_fold_pass(node->left) + constant_fold_pass(node->right);
}
