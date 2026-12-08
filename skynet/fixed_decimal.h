#ifndef SKYNET_FIXED_DECIMAL_H
#define SKYNET_FIXED_DECIMAL_H
#include <stdint.h>
typedef struct {
    int64_t value;
    uint8_t scale;
    char unit[4];
} fixed_decimal;
fixed_decimal fd_make(int64_t v, uint8_t s, const char *u);
#endif
