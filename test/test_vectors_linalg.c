// testnet SC linalg test vectors (paper only)
static int matmul_vec[4] = {1,0,0,1};
int verify_linalg(void) {
    return matmul_vec[0] + matmul_vec[3];
}
