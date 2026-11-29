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

