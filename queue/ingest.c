#include <stdint.h>
#include <stdbool.h>

struct job { uint64_t id; uint64_t hash; uint64_t owner; uint64_t ts; };
static struct job q[64];
static int qn;

bool ingest(uint64_t jid, uint64_t h, uint64_t now, uint64_t me) {
    for (int i = 0; i < qn; i++) {
        if (q[i].id == jid && q[i].hash == h) return false;
        if (q[i].owner == me && now > q[i].ts + 300) { q[i].owner = 0; }
        if (q[i].owner && now < q[i].ts + 300) continue;
    }
    if (qn < 64) {
        q[qn].id = jid; q[qn].hash = h; q[qn].owner = me; q[qn].ts = now; qn++;
    }
    return true;
}
