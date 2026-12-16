int ai_lang_check_numeric(const char *lit) {
    if (!lit) return 0;
    if (*lit == '0' && (lit[1] == 'x' || lit[1] == 'b')) return 1;
    while (*lit) { if (*lit < '0' || *lit > '9') return 0; lit++; }
    return 1;
}
#include "type_checker.h"

int check_resource_lifetime(ASTNode *node) {
    if (!node) return 0;
    if (node->kind == AST_RESOURCE) {
        if (node->lifetime == 0) return -1;
    }
    return check_resource_lifetime(node->next);
}
