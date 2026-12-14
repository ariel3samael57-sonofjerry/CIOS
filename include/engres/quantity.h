#ifndef ENGRES_QUANTITY_H
#define ENGRES_QUANTITY_H

typedef struct {
    double value;
    int unit_id;
} quantity_t;

quantity_t quantity_make(double v, int u);

#endif
