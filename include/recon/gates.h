#ifndef RECON_GATES_H
#define RECON_GATES_H

static inline int recon_and(int a, int b) { return a & b; }
static inline int recon_or(int a, int b) { return a | b; }
static inline int recon_not(int a) { return !a; }
static inline int recon_xor(int a, int b) { return a ^ b; }

#endif /* RECON_GATES_H */
