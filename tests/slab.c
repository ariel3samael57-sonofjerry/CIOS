#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* Stub declarations for the kernel slab allocator API */
void *kmalloc(size_t size);
void kfree(void *ptr);

int main(void) {
    /* Test 1: Basic allocation and free */
    void *p1 = kmalloc(64);
    if (!p1) {
        fprintf(stderr, "FAIL: kmalloc(64) returned NULL\n");
        return 1;
    }
    memset(p1, 0xAA, 64);
    kfree(p1);

    /* Test 2: Multiple allocations of same size */
    void *ptrs[10];
    for (int i = 0; i < 10; i++) {
        ptrs[i] = kmalloc(128);
        if (!ptrs[i]) {
            fprintf(stderr, "FAIL: kmalloc(128) returned NULL at index %d\n", i);
            return 1;
        }
        memset(ptrs[i], i, 128);
    }
    for (int i = 0; i < 10; i++) {
        kfree(ptrs[i]);
    }

    /* Test 3: Reuse after free */
    void *p2 = kmalloc(256);
    if (!p2) {
        fprintf(stderr, "FAIL: kmalloc(256) returned NULL\n");
        return 1;
    }
    kfree(p2);
    void *p3 = kmalloc(256);
    if (!p3) {
        fprintf(stderr, "FAIL: kmalloc(256) returned NULL on reuse\n");
        return 1;
    }
    kfree(p3);

    printf("PASS: slab alloc/free patterns\n");
    return 0;
}
