#include <stdio.h>
#include <string.h>

typedef struct {
    int mass;
    int length;
    int time;
    int current;
    int temperature;
    int amount;
    int luminous;
} Dimensions;

static int dims_equal(const Dimensions *a, const Dimensions *b) {
    return a->mass == b->mass &&
           a->length == b->length &&
           a->time == b->time &&
           a->current == b->current &&
           a->temperature == b->temperature &&
           a->amount == b->amount &&
           a->luminous == b->luminous;
}

static void dims_add(Dimensions *out, const Dimensions *a, const Dimensions *b) {
    out->mass = a->mass + b->mass;
    out->length = a->length + b->length;
    out->time = a->time + b->time;
    out->current = a->current + b->current;
    out->temperature = a->temperature + b->temperature;
    out->amount = a->amount + b->amount;
    out->luminous = a->luminous + b->luminous;
}

static void dims_sub(Dimensions *out, const Dimensions *a, const Dimensions *b) {
    out->mass = a->mass - b->mass;
    out->length = a->length - b->length;
    out->time = a->time - b->time;
    out->current = a->current - b->current;
    out->temperature = a->temperature - b->temperature;
    out->amount = a->amount - b->amount;
    out->luminous = a->luminous - b->luminous;
}

int seal_dimcheck(const Dimensions *lhs, const Dimensions *rhs) {
    Dimensions diff;
    dims_sub(&diff, lhs, rhs);
    return dims_equal(&diff, &(Dimensions){0, 0, 0, 0, 0, 0, 0});
}

int main(void) {
    Dimensions force = {1, 1, -2, 0, 0, 0, 0};
    Dimensions mass_accel = {1, 1, -2, 0, 0, 0, 0};
    Dimensions energy = {1, 2, -2, 0, 0, 0, 0};
    Dimensions power = {1, 2, -3, 0, 0, 0, 0};

    if (seal_dimcheck(&force, &mass_accel) != 1) {
        fprintf(stderr, "FAIL: force != mass*accel\n");
        return 1;
    }

    if (seal_dimcheck(&energy, &power) != 0) {
        fprintf(stderr, "FAIL: energy == power (should differ)\n");
        return 1;
    }

    Dimensions work = {1, 2, -2, 0, 0, 0, 0};
    if (seal_dimcheck(&energy, &work) != 1) {
        fprintf(stderr, "FAIL: energy != work\n");
        return 1;
    }

    printf("PASS\n");
    return 0;
}
