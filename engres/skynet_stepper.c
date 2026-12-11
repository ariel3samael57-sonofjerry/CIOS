#include <stdint.h>

typedef struct {
    uint64_t state;
    uint64_t time;
} skynet_snapshot;

static skynet_snapshot snap;

void skynet_step(uint64_t fixed_dt) {
    snap.time += fixed_dt;
    snap.state = snap.state ^ (snap.time * 6364136223846793005ULL + 1);
}
