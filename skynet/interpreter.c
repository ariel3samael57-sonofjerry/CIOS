#include <stdint.h>

enum { OP_ADD=1, OP_SUB, OP_MUL, OP_DIV };

int64_t skynet_interp(uint8_t *bc, int64_t *stack, int sp) {
    for (;;) {
        uint8_t op = *bc++;
        if (op == OP_ADD) stack[sp-2] += stack[sp-1], sp--;
        else if (op == OP_SUB) stack[sp-2] -= stack[sp-1], sp--;
        else if (op == OP_MUL) stack[sp-2] *= stack[sp-1], sp--;
        else if (op == OP_DIV) stack[sp-2] /= stack[sp-1], sp--;
        else break;
    }
    return stack[sp-1];
}
/*
 * Basic exception handling mechanism for Skynet bytecode interpreter
 */

#include <stdio.h>
#include <stdlib.h>

typedef struct {
    int code;
    char *message;
} Exception;

void raise_exception(Exception *e) {
    fprintf(stderr, "Exception %d: %s\n", e->code, e->message);
    exit(EXIT_FAILURE);
}

void handle_exception(Exception *e) {
    if (e != NULL) {
        free(e->message);
        free(e);
    }
}

int main() {
    Exception *e = malloc(sizeof(Exception));
    e->code = 404;
    e->message = strdup("Resource not found");
    raise_exception(e);
    return 0;
}

