#include <stdint.h>

static uint32_t mc_run(uint32_t pos, uint32_t vol) {
  uint32_t s = 0;
  for (uint32_t i = 0; i < 1000; i++) s += (pos * (vol + i % 7)) / 100;
  return s;
}

int paper_monte_carlo_position_sizing_stress(void) {
  uint32_t r = mc_run(1000, 50);
  return (r > 40000000) ? 0 : 1;
}
