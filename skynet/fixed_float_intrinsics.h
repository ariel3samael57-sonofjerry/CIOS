#ifndef SKYNET_FIXED_FLOAT_INTRINSICS_H
#define SKYNET_FIXED_FLOAT_INTRINSICS_H

static inline float skynet_fixed_to_float(int fixed, int frac_bits) {
    return (float)fixed / (1 << frac_bits);
}

static inline int skynet_float_to_fixed(float f, int frac_bits) {
    return (int)(f * (1 << frac_bits));
}

#endif
