#include <stdint.h>

typedef int32_t fixed_t;
#define FIXED_SHIFT 16

static const struct { fixed_t a; fixed_t b; fixed_t sum; } vec[] = {
    { 0x00010000, 0x00020000, 0x00030000 },
    { 0xFFFF0000, 0x00010000, 0x00000000 },
};

int main(void) { return (int)(vec[0].sum + vec[1].sum); }
