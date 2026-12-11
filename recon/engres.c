#include <stdint.h>

uint8_t recon_and(uint8_t a, uint8_t b) { return a & b; }
uint8_t recon_or(uint8_t a, uint8_t b) { return a | b; }
uint8_t recon_xor(uint8_t a, uint8_t b) { return a ^ b; }

int main(void) { return recon_and(1,1) != 1; }
