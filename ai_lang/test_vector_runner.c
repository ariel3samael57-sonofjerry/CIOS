int run_numeric_ops(int a, int b, int op) {
    if (op == 0) return a + b;
    if (op == 1) return a - b;
    if (op == 2) return a * b;
    return 0;
}

int run_test_vectors(void) {
    if (run_numeric_ops(2, 3, 0) != 5) return 0;
    if (run_numeric_ops(5, 2, 1) != 3) return 0;
    if (run_numeric_ops(4, 3, 2) != 12) return 0;
    return 1;
}
