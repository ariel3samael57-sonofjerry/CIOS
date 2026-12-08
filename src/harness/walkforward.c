#include <stddef.h>
#include <stdint.h>

void cios_generate_synth_wf_equity(uint64_t *eq, size_t steps, uint64_t base) {
    for (size_t i = 0; i < steps; i++) {
        eq[i] = base + (i * 73) - ((i / 5) * 41);
        if (eq[i] < 1000) eq[i] = 1000;
    }
}
