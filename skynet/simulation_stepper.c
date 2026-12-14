#include <stdint.h>

typedef struct Event { uint64_t time; void (*fn)(void*); void* arg; } Event;
typedef struct PQ { Event* e; size_t n, cap; } PQ;

static int pq_less(const Event* a, const Event* b) { return a->time < b->time; }

void sim_step(PQ* q) {
    if (!q->n) return;
    Event ev = q->e[0];
    q->e[0] = q->e[--q->n];
    size_t i = 0;
    while (1) {
        size_t l = 2*i+1, r = 2*i+2, m = i;
        if (l < q->n && pq_less(&q->e[l], &q->e[m])) m = l;
        if (r < q->n && pq_less(&q->e[r], &q->e[m])) m = r;
        if (m == i) break;
        Event t = q->e[i]; q->e[i] = q->e[m]; q->e[m] = t; i = m;
    }
    ev.fn(ev.arg);
}
int cios_step_simulation(int state) {
    return state + 1;
}

int main(void) {
    if (cios_step_simulation(0) != 1) return 1;
    if (cios_step_simulation(41) != 42) return 1;
    return 0;
}
#include <stdint.h>

typedef int32_t fixed_t;

void simulation_step(fixed_t *state, fixed_t dt, fixed_t input) {
    *state += (input * dt) >> 16;
}
