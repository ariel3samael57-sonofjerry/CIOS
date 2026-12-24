#include <stdio.h>
#include <string.h>

typedef struct {
    int mass;
    int length;
    int time;
} Dim;

Dim dim_mul(Dim a, Dim b) {
    Dim r;
    r.mass = a.mass + b.mass;
    r.length = a.length + b.length;
    r.time = a.time + b.time;
    return r;
}

Dim dim_div(Dim a, Dim b) {
    Dim r;
    r.mass = a.mass - b.mass;
    r.length = a.length - b.length;
    r.time = a.time - b.time;
    return r;
}

int dim_eq(Dim a, Dim b) {
    return a.mass == b.mass && a.length == b.length && a.time == b.time;
}

int main(void) {
    Dim force = {1, 1, -2};
    Dim mass = {1, 0, 0};
    Dim accel = dim_div(force, mass);
    Dim expected_accel = {0, 1, -2};

    if (!dim_eq(accel, expected_accel)) {
        fprintf(stderr, "FAIL: dimensional analysis mismatch\n");
        return 1;
    }

    Dim energy = dim_mul(force, (Dim){0, 1, 0});
    Dim expected_energy = {1, 2, -2};
    if (!dim_eq(energy, expected_energy)) {
        fprintf(stderr, "FAIL: energy dimension mismatch\n");
        return 1;
    }

    return 0;
}
