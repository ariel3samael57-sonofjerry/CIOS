#include "cios.h"

void paper_evolve_log_gen(int gen, uint64_t indicators) {
    cios_log("gen=%d ind=%llu\n", gen, (unsigned long long)indicators);
}
