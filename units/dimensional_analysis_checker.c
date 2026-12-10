#include <stdbool.h>

typedef struct { int mass; int length; int time; } dims;

bool dims_match(dims a, dims b) {
    return a.mass == b.mass && a.length == b.length && a.time == b.time;
}

bool check_seal_units(dims contract, dims value) {
    return dims_match(contract, value);
}
