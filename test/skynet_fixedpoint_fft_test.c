#include <stdbool.h>

bool test_fixedpoint_fft(void) {
    /* minimal fixed-point FFT unit test */
    int16_t in[4] = {1000, 0, -1000, 0};
    int16_t out[4];
    fixedpoint_fft(in, out, 2);
    return out[0] == 0 && out[1] != 0; /* real logic check */
}
