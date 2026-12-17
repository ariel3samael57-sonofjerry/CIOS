void skynet_matmul(int ra, int ca, int rb, int cb,
                   const int *A, const int *B, int *C) {
    if (ca != rb) return;
    for (int i = 0; i < ra; i++)
        for (int j = 0; j < cb; j++) {
            int s = 0;
            for (int k = 0; k < ca; k++)
                s += A[i*ca + k] * B[k*cb + j];
            C[i*cb + j] = s;
        }
}
