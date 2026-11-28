#ifndef SPINLOCK_H
#define SPINLOCK_H

/*
 * CIOS spinlock API (job #99).
 *
 * The spinlock primitive lives in the arch HAL: spinlock_t,
 * spin_lock() and spin_unlock() are declared in arch_hal.h and
 * implemented per-arch (x86_64: xchg -- job #100, arch/x86_64/hal.c).
 * This header is a thin wrapper so includers of <spinlock.h> get the
 * canonical declarations. It deliberately does NOT define its own
 * spinlock_t and does NOT include <arch/atomic.h>, which does not
 * exist in the tree (the original Colab patch did both, and used an
 * undefined atomic_t).
 *
 * A spinlock_t must be zero-initialised before use (static storage
 * or an explicit = { 0 }).
 */

#include "arch_hal.h"

#endif /* SPINLOCK_H */
