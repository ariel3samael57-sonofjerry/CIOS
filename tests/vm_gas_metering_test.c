#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>

typedef struct {
    uint64_t limit;
    uint64_t consumed;
} gas_meter_t;

static inline void gas_meter_init(gas_meter_t *m, uint64_t limit) {
    m->limit = limit;
    m->consumed = 0;
}

static inline bool gas_meter_consume(gas_meter_t *m, uint64_t amount) {
    if (m->consumed > m->limit - amount) return false;
    m->consumed += amount;
    return true;
}

static inline uint64_t gas_meter_remaining(const gas_meter_t *m) {
    return m->limit - m->consumed;
}

static inline bool gas_meter_exhausted(const gas_meter_t *m) {
    return m->consumed >= m->limit;
}

static int test_init_zero_limit(void) {
    gas_meter_t m;
    gas_meter_init(&m, 0);
    return m.limit == 0 && m.consumed == 0 ? 0 : 1;
}

static int test_init_nonzero_limit(void) {
    gas_meter_t m;
    gas_meter_init(&m, 1000);
    return m.limit == 1000 && m.consumed == 0 ? 0 : 1;
}

static int test_consume_within_limit(void) {
    gas_meter_t m;
    gas_meter_init(&m, 1000);
    if (!gas_meter_consume(&m, 100)) return 1;
    if (m.consumed != 100) return 2;
    if (gas_meter_remaining(&m) != 900) return 3;
    return 0;
}

static int test_consume_exact_limit(void) {
    gas_meter_t m;
    gas_meter_init(&m, 500);
    if (!gas_meter_consume(&m, 500)) return 1;
    if (m.consumed != 500) return 2;
    if (!gas_meter_exhausted(&m)) return 3;
    return 0;
}

static int test_consume_over_limit(void) {
    gas_meter_t m;
    gas_meter_init(&m, 500);
    if (gas_meter_consume(&m, 501)) return 1;
    if (m.consumed != 0) return 2;
    return 0;
}

static int test_consume_multiple_steps(void) {
    gas_meter_t m;
    gas_meter_init(&m, 1000);
    if (!gas_meter_consume(&m, 300)) return 1;
    if (!gas_meter_consume(&m, 400)) return 2;
    if (!gas_meter_consume(&m, 200)) return 3;
    if (m.consumed != 900) return 4;
    if (gas_meter_remaining(&m) != 100) return 5;
    if (gas_meter_consume(&m, 101)) return 6;
    return 0;
}

static int test_overflow_protection(void) {
    gas_meter_t m;
    gas_meter_init(&m, UINT64_MAX);
    if (!gas_meter_consume(&m, UINT64_MAX / 2)) return 1;
    if (!gas_meter_consume(&m, UINT64_MAX / 2)) return 2;
    if (gas_meter_consume(&m, 1)) return 3;
    return 0;
}

static int test_zero_consumption(void) {
    gas_meter_t m;
    gas_meter_init(&m, 100);
    if (!gas_meter_consume(&m, 0)) return 1;
    if (m.consumed != 0) return 2;
    return 0;
}

typedef int (*test_fn)(void);

static const struct { const char *name; test_fn fn; } tests[] = {
    {"init_zero_limit", test_init_zero_limit},
    {"init_nonzero_limit", test_init_nonzero_limit},
    {"consume_within_limit", test_consume_within_limit},
    {"consume_exact_limit", test_consume_exact_limit},
    {"consume_over_limit", test_consume_over_limit},
    {"consume_multiple_steps", test_consume_multiple_steps},
    {"overflow_protection", test_overflow_protection},
    {"zero_consumption", test_zero_consumption},
};

int main(void) {
    int passed = 0, failed = 0;
    for (size_t i = 0; i < sizeof(tests)/sizeof(tests[0]); i++) {
        int r = tests[i].fn();
        if (r == 0) passed++;
        else failed++;
    }
    return failed == 0 ? 0 : 1;
}
