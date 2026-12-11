/* units stub: dimensional analysis placeholder */
int skynet_units_check(int a, int b) {
    (void)a; (void)b;
    return 0; /* stub: always compatible */
}
#include <stdbool.h>

int units_check(int dim_a, int dim_b) {
    return dim_a == dim_b;
}

int units_mul(int dim_a, int dim_b) {
    return dim_a + dim_b;
}

int units_div(int dim_a, int dim_b) {
    return dim_a - dim_b;
}

typedef struct {
    int mass;
    int length;
    int time;
} UnitDim;

bool units_compatible(UnitDim a, UnitDim b) {
    return a.mass == b.mass && a.length == b.length && a.time == b.time;
}

UnitDim units_add(UnitDim a, UnitDim b) {
    if (!units_compatible(a, b)) {
        return (UnitDim){0,0,0};
    }
    return a;
}
