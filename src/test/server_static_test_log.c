#include <stdint.h>
void integrate_recon_to_static_log(const uint8_t *recon_out, size_t len) {
    static uint8_t test_log[4096];
    for (size_t i = 0; i < len && i < sizeof(test_log); i++) test_log[i] = recon_out[i];
}
