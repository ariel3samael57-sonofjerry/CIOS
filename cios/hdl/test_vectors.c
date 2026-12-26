#include <stdint.h>
#include <stddef.h>

typedef struct {
    const char *name;
    const char *input;
    const char *expected;
} hdl_test_vector;

static const hdl_test_vector vectors[] = {
    {
        "assign_simple",
        "assign y = a & b;",
        "wire y;\nwire a;\nwire b;\nassign y = a & b;\n"
    },
    {
        "module_header",
        "module top(input a, output y);",
        "module top(\n  input a,\n  output y\n);\n"
    },
    {
        "invalid_syntax",
        "assign y = ;",
        "ERROR: missing operand\n"
    }
};

size_t hdl_test_vector_count(void) {
    return sizeof(vectors) / sizeof(vectors[0]);
}

const hdl_test_vector *hdl_test_vector_at(size_t idx) {
    if (idx >= hdl_test_vector_count()) return NULL;
    return &vectors[idx];
}

int hdl_test_vector_match(size_t idx, const char *actual) {
    const hdl_test_vector *v = hdl_test_vector_at(idx);
    if (!v) return 0;
    size_t len = 0;
    while (v->expected[len]) len++;
    for (size_t i = 0; i < len; i++) {
        if (actual[i] != v->expected[i]) return 0;
    }
    return actual[len] == '\0';
}
