#include <cios/ffi.h>
#include <string.h>

cios_ptr cios_ffi_alloc(cios_size size, cios_size align) {
    (void)align;
    extern void* kmalloc(size_t);
    return kmalloc(size);
}

void cios_ffi_free(cios_ptr ptr) {
    extern void kfree(void*);
    kfree(ptr);
}

void cios_ffi_memcpy(cios_ptr dst, cios_cptr src, cios_size n) {
    __builtin_memcpy(dst, src, n);
}

void cios_ffi_memset(cios_ptr dst, cios_i8 val, cios_size n) {
    __builtin_memset(dst, val, n);
}

cios_i32 cios_ffi_memcmp(cios_cptr a, cios_cptr b, cios_size n) {
    return __builtin_memcmp(a, b, n);
}

cios_size cios_ffi_strlen(cios_cptr s) {
    cios_size n = 0;
    while (((const char*)s)[n]) n++;
    return n;
}
