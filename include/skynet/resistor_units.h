#ifndef SKYNET_RESISTOR_UNITS_H
#define SKYNET_RESISTOR_UNITS_H

typedef struct {
    double value;
    const char *unit;
} resistance_t;

typedef struct {
    double value;
    const char *unit;
} conductance_t;

#endif /* SKYNET_RESISTOR_UNITS_H */
