#ifndef SKY_VEC_H
#define SKY_VEC_H

typedef struct {
    float x, y, z, w;
} vec4;

static inline vec4 vec4_zero(void) {
    vec4 v = {0.0f, 0.0f, 0.0f, 0.0f};
    return v;
}

#endif
