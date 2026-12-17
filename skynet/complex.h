#ifndef SKYNET_COMPLEX_H
#define SKYNET_COMPLEX_H
typedef struct { double r, i; } cpx;
static inline cpx cpx_add(cpx a, cpx b) { cpx r = {a.r+b.r, a.i+b.i}; return r; }
#endif
