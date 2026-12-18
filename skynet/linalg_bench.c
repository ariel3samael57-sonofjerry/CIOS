#include <stdint.h>

static void matmul_bench(uint32_t n) {
    (void)n;
}

void linalg_harness_run(void) {
    matmul_bench(64);
}
