#include <stdint.h>

int64_t fixed64_mul(int64_t a, int64_t b, unsigned shift) {
    return (int64_t)(((__int128)a * b) >> shift);
}
