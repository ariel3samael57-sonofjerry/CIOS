/* paper sim only */
void skynet_step_vec2(float *f, int n) {
    for (int i = 0; i < n; i += 2) {
        float x = f[i], y = f[i+1];
        f[i] = x * 0.99f - y * 0.01f;
        f[i+1] = y * 0.99f + x * 0.01f;
    }
}
