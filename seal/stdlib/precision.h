#ifndef SEAL_STDLIB_PRECISION_H
#define SEAL_STDLIB_PRECISION_H

typedef enum {
    SEAL_PREC_SINGLE = 0,
    SEAL_PREC_DOUBLE = 1,
    SEAL_PREC_QUAD   = 2
} seal_precision_mode_t;

static seal_precision_mode_t seal_precision = SEAL_PREC_DOUBLE;

static inline void seal_set_precision(seal_precision_mode_t m) {
    seal_precision = m;
}

#endif
