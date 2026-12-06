void skynet_transpose(const int *in, int *out, int r, int c) {
    for (int i = 0; i < r; i++)
        for (int j = 0; j < c; j++)
            out[j * r + i] = in[i * c + j];
}
