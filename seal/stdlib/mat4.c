void seal_mat4_mul(float o[16], const float a[16], const float b[16]) {
    for (int i = 0; i < 4; i++)
        for (int j = 0; j < 4; j++) {
            float s = 0;
            for (int k = 0; k < 4; k++)
                s += a[i*4+k] * b[k*4+j];
            o[i*4+j] = s;
        }
}
