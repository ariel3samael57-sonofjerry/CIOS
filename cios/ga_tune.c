#include <stdint.h>
static uint32_t fitness(uint32_t p) { return (p * 1103515245u + 12345u) & 0x7fffffffu; }
uint32_t ga_tune(uint32_t pop[4]) {
  for (int g=0; g<8; g++) for (int i=0; i<4; i++) pop[i] = fitness(pop[i]) ^ (pop[(i+1)%4] >> 1);
  uint32_t best=pop[0]; for (int i=1; i<4; i++) if (fitness(pop[i]) > fitness(best)) best=pop[i];
  return best;
}
