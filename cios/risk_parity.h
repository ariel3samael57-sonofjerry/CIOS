#ifndef CIOS_RISK_PARITY_H
#define CIOS_RISK_PARITY_H

typedef struct {
    double vol;
    double weight;
} Asset;

int risk_parity_allocate(Asset *assets, int n);

#endif
