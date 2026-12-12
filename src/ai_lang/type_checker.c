#include "type_checker.h"

int check_resource_lifetime(ASTNode *node) {
    if (!node) return 0;
    if (node->kind == AST_RESOURCE) {
        if (node->lifetime == 0) return -1;
    }
    return check_resource_lifetime(node->next);
}
