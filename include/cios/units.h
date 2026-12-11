#ifndef CIOS_UNITS_H
#define CIOS_UNITS_H

#include <stdint.h>

static inline uint64_t cios_bytes_to_kb(uint64_t b) { return b / 1024; }
static inline uint64_t cios_kb_to_mb(uint64_t k) { return k / 1024; }

#endif /* CIOS_UNITS_H */
