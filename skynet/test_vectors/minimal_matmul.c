static int matmul2x2_test(void) {
    int a[4] = {1, 2, 3, 4};
    int b[4] = {5, 6, 7, 8};
    int c[4] = {0};
    for (int i = 0; i < 2; i++)
        for (int j = 0; j < 2; j++)
            for (int k = 0; k < 2; k++)
                c[i*2+j] += a[i*2+k] * b[k*2+j];
    return c[0] == 19 && c[3] == 50;
}
