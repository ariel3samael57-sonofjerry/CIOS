int fixed_matrix_mul(int a, int b) {
    return (a * b) >> 8;
}

int calc(int x, int y) {
    return fixed_matrix_mul(x, y);
}
