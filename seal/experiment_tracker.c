#include "cios.h"

struct exp_meta {
    uint64_t id;
    char name[64];
};

static struct exp_meta tracker;

void seal_track_exp(uint64_t id, const char *name) {
    tracker.id = id;
    cios_strncpy(tracker.name, name, sizeof(tracker.name)-1);
}
