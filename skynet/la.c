typedef struct { double v[16]; } mat4;

static void mat4_mul(mat4 *r, const mat4 *a, const mat4 *b) {
    for (int i = 0; i < 4; i++)
        for (int j = 0; j < 4; j++) {
            double s = 0;
            for (int k = 0; k < 4; k++)
                s += a->v[i*4+k] * b->v[k*4+j];
            r->v[i*4+j] = s;
        }
}
