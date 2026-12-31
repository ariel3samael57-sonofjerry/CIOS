#ifndef CIOS_MFI_H
#define CIOS_MFI_H

#include <stdint.h>
#include <stddef.h>

typedef struct { double close, high, low, volume; } CiosBar;
int cios_mfi(const CiosBar *bars, size_t n, size_t period, double *out);

#endif
