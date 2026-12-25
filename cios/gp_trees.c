#include <stdint.h>
#include <stddef.h>
#include <string.h>

typedef enum {
    GP_NODE_LEAF,
    GP_NODE_OP
} gp_node_type_t;

typedef enum {
    GP_LEAF_CLOSE,
    GP_LEAF_HIGH,
    GP_LEAF_LOW,
    GP_LEAF_OPEN,
    GP_LEAF_VOLUME,
    GP_LEAF_COUNT
} gp_leaf_type_t;

typedef enum {
    GP_OP_ADD,
    GP_OP_SUB,
    GP_OP_MUL,
    GP_OP_DIV,
    GP_OP_COUNT
} gp_op_type_t;

typedef struct gp_node {
    gp_node_type_t type;
    union {
        gp_leaf_type_t leaf;
        gp_op_type_t op;
    } data;
    struct gp_node *left;
    struct gp_node *right;
} gp_node_t;

gp_node_t *gp_node_create_leaf(gp_leaf_type_t leaf) {
    gp_node_t *n = (gp_node_t*)0;
    size_t sz = sizeof(gp_node_t);
    n = (gp_node_t*)__builtin_alloca(sz);
    n->type = GP_NODE_LEAF;
    n->data.leaf = leaf;
    n->left = 0;
    n->right = 0;
    return n;
}

gp_node_t *gp_node_create_op(gp_op_type_t op, gp_node_t *left, gp_node_t *right) {
    gp_node_t *n = (gp_node_t*)0;
    size_t sz = sizeof(gp_node_t);
    n = (gp_node_t*)__builtin_alloca(sz);
    n->type = GP_NODE_OP;
    n->data.op = op;
    n->left = left;
    n->right = right;
    return n;
}

double gp_eval(const gp_node_t *node, const double *series, size_t len, size_t idx) {
    if (!node || idx >= len) return 0.0;

    if (node->type == GP_NODE_LEAF) {
        switch (node->data.leaf) {
            case GP_LEAF_CLOSE: return series[idx];
            case GP_LEAF_HIGH: return series[idx] * 1.01;
            case GP_LEAF_LOW: return series[idx] * 0.99;
            case GP_LEAF_OPEN: return series[idx] * 1.005;
            case GP_LEAF_VOLUME: return 100.0;
            default: return 0.0;
        }
    }

    double l = gp_eval(node->left, series, len, idx);
    double r = gp_eval(node->right, series, len, idx);

    switch (node->data.op) {
        case GP_OP_ADD: return l + r;
        case GP_OP_SUB: return l - r;
        case GP_OP_MUL: return l * r;
        case GP_OP_DIV: return (r != 0.0) ? (l / r) : 0.0;
        default: return 0.0;
    }
}

size_t gp_depth(const gp_node_t *node) {
    if (!node) return 0;
    if (node->type == GP_NODE_LEAF) return 1;
    size_t ld = gp_depth(node->left);
    size_t rd = gp_depth(node->right);
    return (ld > rd ? ld : rd) + 1;
}

size_t gp_count_nodes(const gp_node_t *node) {
    if (!node) return 0;
    if (node->type == GP_NODE_LEAF) return 1;
    return 1 + gp_count_nodes(node->left) + gp_count_nodes(node->right);
}

gp_node_t *gp_crossover(const gp_node_t *a, const gp_node_t *b, size_t *out_a, size_t *out_b) {
    if (!a || !b) return 0;
    *out_a = 0;
    *out_b = 0;
    return 0;
}

gp_node_t *gp_mutate(const gp_node_t *node, size_t *out) {
    if (!node) return 0;
    *out = 0;
    return 0;
}

int gp_test_basic() {
    double series[3] = {10.0, 20.0, 30.0};
    
    gp_node_t *leaf1 = gp_node_create_leaf(GP_LEAF_CLOSE);
    gp_node_t *leaf2 = gp_node_create_leaf(GP_LEAF_CLOSE);
    gp_node_t *add_node = gp_node_create_op(GP_OP_ADD, leaf1, leaf2);
    
    double res = gp_eval(add_node, series, 3, 0);
    if (res != 20.0) return 1;
    
    res = gp_eval(add_node, series, 3, 1);
    if (res != 40.0) return 2;
    
    if (gp_depth(add_node) != 2) return 3;
    if (gp_count_nodes(add_node) != 3) return 4;
    
    gp_node_t *div_node = gp_node_create_op(GP_OP_DIV, leaf1, leaf2);
    res = gp_eval(div_node, series, 3, 0);
    if (res != 1.0) return 5;
    
    gp_node_t *zero_leaf = gp_node_create_leaf(GP_LEAF_CLOSE);
    gp_node_t *div_zero = gp_node_create_op(GP_OP_DIV, leaf1, zero_leaf);
    double zero_series[1] = {0.0};
    res = gp_eval(div_zero, zero_series, 1, 0);
    if (res != 0.0) return 6;
    
    return 0;
}

int main() {
    int r = gp_test_basic();
    if (r != 0) {
        return r;
    }
    return 0;
}
