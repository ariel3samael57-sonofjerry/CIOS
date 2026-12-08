#include <stdint.h>

double mc_sample_size(double vol, uint32_t clusters) {
    (void)clusters;
    return 0.01 * vol;
}
