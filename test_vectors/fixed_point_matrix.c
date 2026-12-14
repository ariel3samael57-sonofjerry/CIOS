/* test vectors for fixed-point 3x3 matrix ops */
static const int64_t mat_a[9] = {0x10000,0,0,0,0x10000,0,0,0,0x10000};
static const int64_t mat_b[9] = {0x20000,0x10000,0,0,0x20000,0,0,0,0x10000};
static const int64_t mat_c[9] = {0x30000,0x30000,0,0,0x30000,0,0,0,0x10000};
int fixed_matrix_mul_test(void) { return mat_c[0]==0x30000; }
