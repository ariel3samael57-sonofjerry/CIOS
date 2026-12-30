#include <stdint.h>
#include <stdbool.h>

typedef enum {
    TC_OK,
    TC_TYPE_MISMATCH,
    TC_NULL_DEREF,
    TC_OVERFLOW,
    TC_INVALID_CAST
} tc_result_t;

typedef struct {
    uint64_t value;
    bool is_null;
    bool is_signed;
} tc_value_t;

tc_result_t tc_check_add(tc_value_t a, tc_value_t b) {
    if (a.is_null || b.is_null) return TC_NULL_DEREF;
    if (a.is_signed != b.is_signed) return TC_TYPE_MISMATCH;
    if (a.is_signed) {
        int64_t sa = (int64_t)a.value;
        int64_t sb = (int64_t)b.value;
        if (sb > 0 && sa > INT64_MAX - sb) return TC_OVERFLOW;
        if (sb < 0 && sa < INT64_MIN - sb) return TC_OVERFLOW;
    } else {
        if (a.value > UINT64_MAX - b.value) return TC_OVERFLOW;
    }
    return TC_OK;
}

tc_result_t tc_check_cast(tc_value_t src, bool to_signed) {
    if (src.is_null) return TC_NULL_DEREF;
    if (src.is_signed == to_signed) return TC_OK;
    if (!to_signed && src.is_signed) {
        if ((int64_t)src.value < 0) return TC_INVALID_CAST;
    }
    return TC_OK;
}

tc_result_t tc_check_null_deref(tc_value_t v) {
    if (v.is_null) return TC_NULL_DEREF;
    return TC_OK;
}
