#include <stdbool.h>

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
