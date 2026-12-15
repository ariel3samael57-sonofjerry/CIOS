#include <stdint.h>

uint8_t recon_and(uint8_t a, uint8_t b) { return a & b; }
int engres_load(const char *path, void *buf, size_t n) { (void)path; (void)buf; (void)n; return 0; }
int engres_run(int kit, int *out) { (void)kit; *out=0; return 0; }
uint8_t recon_or(uint8_t a, uint8_t b) { return a | b; }
uint8_t recon_xor(uint8_t a, uint8_t b) { return a ^ b; }

int main(void) { return recon_and(1,1) != 1; }
