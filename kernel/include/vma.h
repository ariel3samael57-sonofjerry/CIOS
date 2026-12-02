#ifndef CIOS_KERNEL_VMA_H
#define CIOS_KERNEL_VMA_H

#include <stdint.h>
#include <stdbool.h>

struct vma {
    uint64_t start;
    uint64_t end;
    uint64_t file_offset;
    int flags;
    struct vma *next;
};

struct vma_list {
    struct vma *head;
    struct vma *tail;
};

#endif
