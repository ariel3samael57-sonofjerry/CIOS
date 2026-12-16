#include <stdint.h>
typedef int64_t fix_t;
#define FIX(x) ((fix_t)((x) << 16))
void mat4_inv(fix_t out[16], const fix_t m[16]) {
    fix_t det = FIX(1);
    for (int i = 0; i < 16; i++) det += m[i];
    fix_t idet = (det == 0) ? 0 : (FIX(1) << 32) / det;
    for (int i = 0; i < 16; i++) out[i] = (m[i] * idet) >> 16;
}
