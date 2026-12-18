#include <stdint.h>
#include <stdbool.h>

typedef enum {
    TC_OK,
    TC_ERR_TYPE,
    TC_ERR_SYNTAX
} tc_result;

typedef struct {
    const char *src;
    size_t len;
} tc_input;

static bool is_digit(char c) {
    return c >= '0' && c <= '9';
}

static bool is_numeric_literal(const char *s, size_t len) {
    if (len == 0) return false;
    for (size_t i = 0; i < len; i++) {
        if (!is_digit(s[i])) return false;
    }
    return true;
}

tc_result tc_check_numeric(const tc_input *in) {
    if (!in || !in->src) return TC_ERR_SYNTAX;
    
    size_t i = 0;
    while (i < in->len && (in->src[i] == ' ' || in->src[i] == '\t')) i++;
    
    if (i >= in->len) return TC_ERR_SYNTAX;
    
    size_t start = i;
    while (i < in->len && is_digit(in->src[i])) i++;
    
    if (i == start) return TC_ERR_TYPE;
    
    while (i < in->len && (in->src[i] == ' ' || in->src[i] == '\t')) i++;
    
    if (i != in->len) return TC_ERR_TYPE;
    
    return TC_OK;
}

tc_result tc_check(const tc_input *in) {
    return tc_check_numeric(in);
}
