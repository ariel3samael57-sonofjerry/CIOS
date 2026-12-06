#include <stdint.h>
#include <stdbool.h>

typedef struct { uint32_t prio; uint32_t id; } pq_item;

bool pq_push(pq_item *q, uint32_t *len, pq_item it) {
    if (*len >= 64) return false;
    q[(*len)++] = it;
    return true;
}

bool pq_pop(pq_item *q, uint32_t *len, pq_item *out) {
    if (*len == 0) return false;
    *out = q[0];
    for (uint32_t i = 0; i < *len-1; i++) q[i] = q[i+1];
    (*len)--;
    return true;
}
