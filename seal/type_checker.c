/*
 * Basic type inference for expressions in SEAL compiler
 */

#include "seal/ast.h"
#include "seal/types.h"

// Function to infer type of an expression
Type* infer_type(Expression* expr) {
    if (expr->type == EXPR_NUMBER) {
        return &int_type;
    } else if (expr->type == EXPR_VARIABLE) {
        return expr->var->type;
    } else if (expr->type == EXPR_BINARY_OP) {
        Type* left_type = infer_type(expr->binary.left);
        Type* right_type = infer_type(expr->binary.right);
        // Simplified example: assume both sides have the same type
        return left_type;
    }
    // Handle other cases as needed
    return NULL;
}

// Example usage
void check_expression(Expression* expr) {
    Type* inferred_type = infer_type(expr);
    if (inferred_type == NULL) {
        fprintf(stderr, "Error: Unable to infer type for expression\n");
    }
}
