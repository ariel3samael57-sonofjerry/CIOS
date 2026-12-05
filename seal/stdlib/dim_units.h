#ifndef SEAL_STDLIB_DIM_UNITS_H
#define SEAL_STDLIB_DIM_UNITS_H

typedef enum {
    UNIT_NONE,
    UNIT_METER,
    UNIT_KILOMETER,
    UNIT_SECOND,
    UNIT_MINUTE,
    UNIT_HOUR,
    UNIT_KILOGRAM,
    UNIT_GRAM,
} Unit;

typedef struct {
    double value;
    Unit unit;
} DimensionedScalar;

int check_dimensional_units(const DimensionedScalar *a, const DimensionedScalar *b);

#endif // SEAL_STDLIB_DIM_UNITS_H
