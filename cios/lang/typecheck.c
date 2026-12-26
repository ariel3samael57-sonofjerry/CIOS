#include <stdint.h>

typedef enum {
    TC_OK = 0,
    TC_TYPE_MISMATCH,
    TC_UNDEFINED_VAR,
    TC_ARITY_MISMATCH
} tc_result_t;

typedef struct {
    const char *name;
    int type;
    int arity;
} tc_symbol_t;

tc_result_t tc_check_call(const tc_symbol_t *sym, int expected_type, int actual_type, int args) {
    if (!sym) return TC_UNDEFINED_VAR;
    if (sym->arity != args) return TC_ARITY_MISMATCH;
    if (sym->type != expected_type) return TC_TYPE_MISMATCH;
    if (actual_type != expected_type) return TC_TYPE_MISMATCH;
    return TC_OK;
}

tc_result_t tc_check_assign(const tc_symbol_t *sym, int new_type) {
    return (sym && sym->type == new_type) ? TC_OK : TC_TYPE_MISMATCH;
}
