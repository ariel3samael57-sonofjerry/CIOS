void seal_matrix_transpose(int *dst, const int *src, int r, int c) {
    for (int i = 0; i < r; i++)
        for (int j = 0; j < c; j++)
            dst[j * r + i] = src[i * c + j];
}
