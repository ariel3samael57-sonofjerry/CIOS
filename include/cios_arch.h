#ifndef CIOS_ARCH_H
#define CIOS_ARCH_H
#if defined(__aarch64__) || defined(__riscv) || defined(__x86_64__)
static inline void cios_base_init(void) {}
#endif
#endif
