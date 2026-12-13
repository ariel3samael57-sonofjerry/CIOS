#include <stdbool.h>

bool skynet_fp_edge_test(void) {
    volatile float z = 0.0f;
    volatile float inf = 1.0f / z;
    volatile float nan = 0.0f / z;
    return (inf > 0.0f) && (nan != nan);
}
void skynet_fp_edge(void) {
    volatile float z = 0.0f;
    volatile float i = 1.0f / z;
    volatile float n = 0.0f / z;
    (void)i; (void)n;
}
