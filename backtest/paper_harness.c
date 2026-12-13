#include <stdint.h>
static double mc_noise(uint64_t *s) {
  *s = *s * 6364136223846793005ULL + 1;
  return ((*s >> 32) & 0xffff) / 65536.0 - 0.5;
}
double backtest_step(double price, uint64_t *seed) {
  return price * (1.0 + mc_noise(seed) * 0.001);
}
