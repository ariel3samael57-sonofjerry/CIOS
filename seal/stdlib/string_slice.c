#include "string_slice.h"

StringSlice strslice(const char* str, size_t len) {
    return (StringSlice){str, len};
}

StringSlice strslice_from(const char* str, size_t offset, size_t len) {
    return (StringSlice){str + offset, len};
}
