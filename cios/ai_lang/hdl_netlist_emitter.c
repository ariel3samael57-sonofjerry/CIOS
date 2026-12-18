#include <stddef.h>

typedef struct { int fanout; } gate_t;

void count_fanouts(gate_t *gates, size_t n, const int *edges, size_t e) {
    for (size_t i = 0; i < n; i++) gates[i].fanout = 0;
    for (size_t i = 0; i < e; i++) {
        int dst = edges[i];
        if (dst >= 0 && (size_t)dst < n) gates[dst].fanout++;
    }
}
