void vec3_cross(float *restrict out, const float *restrict a, const float *restrict b) {
    out[0] = a[1]*b[2] - a[2]*b[1];
    out[1] = a[2]*b[0] - a[0]*b[2];
    out[2] = a[0]*b[1] - a[1]*b[0];
}

int vec3_cross_test(void) {
    float a[3] = {1,0,0}, b[3] = {0,1,0}, r[3];
    vec3_cross(r, a, b);
    return (r[0]==0 && r[1]==0 && r[2]==1) ? 0 : 1;
}
