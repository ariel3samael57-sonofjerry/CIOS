#include <stdint.h>

typedef struct {
    uint32_t offset;
    uint32_t length;
    int kind;
} seal_token_t;

typedef struct {
    seal_token_t *tokens;
    uint32_t count;
    uint32_t capacity;
} seal_syntax_tree_t;

int seal_syntax_parse(const char *src, uint32_t len, seal_syntax_tree_t *out);
