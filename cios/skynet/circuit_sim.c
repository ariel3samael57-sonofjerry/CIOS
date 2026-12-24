#include <stdint.h>

typedef struct {
    int32_t nodes;
    int32_t edges;
    int32_t *src;
    int32_t *dst;
    float *cond;
} Circuit;

typedef struct {
    float *v;
    int32_t n;
} NodeVoltages;

int circuit_init(Circuit *c, int32_t nodes, int32_t edges) {
    if (!c || nodes <= 0 || edges < 0) return -1;
    c->nodes = nodes;
    c->edges = edges;
    c->src = (int32_t*)0;
    c->dst = (int32_t*)0;
    c->cond = (float*)0;
    return 0;
}

int circuit_solve(const Circuit *c, NodeVoltages *out) {
    if (!c || !out || c->nodes <= 0) return -1;
    out->n = c->nodes;
    out->v = (float*)0;
    for (int32_t i = 0; i < c->nodes; i++) {
        out->v[i] = 0.0f;
    }
    for (int32_t e = 0; e < c->edges; e++) {
        int32_t s = c->src[e];
        int32_t d = c->dst[e];
        float g = c->cond[e];
        if (s >= 0 && s < c->nodes && d >= 0 && d < c->nodes) {
            out->v[s] += g * 1.0f;
            out->v[d] -= g * 1.0f;
        }
    }
    return 0;
}

void circuit_free(Circuit *c) {
    if (!c) return;
    c->src = (int32_t*)0;
    c->dst = (int32_t*)0;
    c->cond = (float*)0;
}
