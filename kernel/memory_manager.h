#ifndef KERNEL_MEMORY_MANAGER_H
#define KERNEL_MEMORY_MANAGER_H

#include <stddef.h>

// Memory allocation flags
typedef enum {
    MMF_NONE = 0,
    MMF_ZEROED = 1 << 0,
} mm_flags_t;

// Allocate memory of size bytes
void* kmalloc(size_t size, mm_flags_t flags);

// Free previously allocated memory
void kfree(void* ptr);

#endif // KERNEL_MEMORY_MANAGER_H
