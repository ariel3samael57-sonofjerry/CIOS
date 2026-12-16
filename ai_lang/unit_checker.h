#ifndef AI_LANG_UNIT_CHECKER_H
#define AI_LANG_UNIT_CHECKER_H

typedef struct { int value; } meter_t;
typedef struct { int value; } second_t;

static inline meter_t mul_m_s(meter_t m, second_t s) {
    (void)s; return (meter_t){m.value};
}

#endif
