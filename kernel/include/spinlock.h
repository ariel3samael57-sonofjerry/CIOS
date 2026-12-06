#ifndef SPINLOCK_H
#define SPINLOCK_H

// Arch-specific atomic operations
#include <arch/atomic.h>

typedef struct {
    volatile atomic_t lock;
} spinlock_t;

void spin_lock(spinlock_t *lock);
void spin_unlock(spinlock_t *lock);

#endif // SPINLOCK_H
