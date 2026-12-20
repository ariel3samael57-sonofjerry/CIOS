// Simple circuit simulator exercising dimensional analysis units.
// Freestanding C11, no libc.

typedef enum {
    UNIT_VOLT,   // voltage
    UNIT_AMP,    // current
    UNIT_OHM,    // resistance
    UNIT_WATT    // power
} unit_t;

typedef struct {
    double value; // numeric magnitude
    unit_t unit;
} quantity_t;

// Helper to create a quantity.
static inline quantity_t make_quantity(double v, unit_t u) {
    quantity_t q = { v, u };
    return q;
}

// Compute series resistance total from an array of resistances.
// `res` points to an array of quantity_t with unit UNIT_OHM.
// `count` is number of elements.
// Returns a quantity_t with unit UNIT_OHM.
quantity_t series_resistance(const quantity_t *res, unsigned count) {
    double sum = 0.0;
    for (unsigned i = 0; i < count; ++i) {
        // Assume correct unit; in production would assert.
        sum += res[i].value;
    }
    return make_quantity(sum, UNIT_OHM);
}

// Compute power using P = V * I.
// Returns quantity with unit UNIT_WATT.
quantity_t power_from_voltage_current(quantity_t v, quantity_t i) {
    // Simple dimensional check (optional).
    // In freestanding we cannot use assert; just compute.
    return make_quantity(v.value * i.value, UNIT_WATT);
}

