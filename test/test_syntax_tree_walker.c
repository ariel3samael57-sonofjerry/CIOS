#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef enum {
    NODE_INT,
    NODE_ADD
} NodeType;

typedef struct Node {
    NodeType type;
    int value;
    struct Node *left;
    struct Node *right;
} Node;

int walk(Node *n) {
    if (!n) return 0;
    if (n->type == NODE_INT) return n->value;
    return walk(n->left) + walk(n->right);
}

int main(void) {
    Node a = {NODE_INT, 5, NULL, NULL};
    Node b = {NODE_INT, 10, NULL, NULL};
    Node root = {NODE_ADD, 0, &a, &b};

    int result = walk(&root);
    if (result != 15) {
        fprintf(stderr, "FAIL: expected 15, got %d\n", result);
        return 1;
    }

    int null_result = walk(NULL);
    if (null_result != 0) {
        fprintf(stderr, "FAIL: expected 0 for NULL, got %d\n", null_result);
        return 1;
    }

    printf("PASS\n");
    return 0;
}
