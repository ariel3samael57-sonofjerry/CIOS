#ifndef SEAL_UNITS_H
#define SEAL_UNITS_H

typedef struct {
    int length;
    int mass;
    int time;
} dim_t;

dim_t dim_add(dim_t a, dim_t b);

#endif
