#ifndef SKYNET_UNITS_H
#define SKYNET_UNITS_H

typedef struct { double v; } meter;
typedef struct { double v; } second;

static inline meter m(double v) { meter r = {v}; return r; }
static inline second s(double v) { second r = {v}; return r; }

#endif
