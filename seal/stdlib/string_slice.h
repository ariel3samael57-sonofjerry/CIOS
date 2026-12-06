#ifndef SEAL_STDLIB_STRING_SLICE_H
#define SEAL_STDLIB_STRING_SLICE_H

#include <stddef.h>

typedef struct {
    const char* data;
    size_t length;
} StringSlice;

StringSlice strslice(const char* str, size_t len);
StringSlice strslice_from(const char* str, size_t offset, size_t len);

#endif // SEAL_STDLIB_STRING_SLICE_H
