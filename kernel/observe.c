#include "include/observe.h"
#include "include/kernel.h"

static struct obs_event ring[OBS_RING];
static int head; /* next write */
static int total;

void observe_init(void) {
    head = 0;
    total = 0;
    for (int i = 0; i < OBS_RING; i++)
        ring[i].kind = 0;
}

void observe_post(uint32_t kind, uint32_t code, uint32_t a0, uint32_t pid) {
    ring[head].kind = kind;
    ring[head].code = code;
    ring[head].a0 = a0;
    ring[head].pid = pid;
    ring[head].ticks = timer_ticks();
    head = (head + 1) % OBS_RING;
    if (total < OBS_RING) total++;
}

int observe_count(void) { return total; }

int observe_get(int index, struct obs_event *out) {
    if (!out || index < 0 || index >= total) return -1;
    /* 0 = newest */
    int pos = head - 1 - index;
    while (pos < 0) pos += OBS_RING;
    *out = ring[pos];
    return 0;
}

void observe_report(void) {
    console_write("observe: events=");
    console_write_dec((uint64_t)total);
    console_write(" (newest first)\n");
    int n = total < 12 ? total : 12;
    for (int i = 0; i < n; i++) {
        struct obs_event e;
        if (observe_get(i, &e) < 0) break;
        console_write("  [");
        console_write_dec((uint64_t)e.ticks);
        console_write("] ");
        if (e.kind == OBS_KIND_SYSCALL) console_write("sys ");
        else if (e.kind == OBS_KIND_PROC) console_write("proc ");
        else if (e.kind == OBS_KIND_EVOLVE) console_write("evolv ");
        else if (e.kind == OBS_KIND_POLICY) console_write("pol ");
        else console_write("evt ");
        console_write_dec((uint64_t)e.code);
        console_write(" a0=");
        console_write_dec((uint64_t)e.a0);
        console_write(" pid=");
        console_write_dec((uint64_t)e.pid);
        console_write("\n");
    }
}
