int infer_num_lit_b(void) {
    auto x = 42;
    auto y = 3.14;
    if (sizeof(x) != sizeof(int) || sizeof(y) != sizeof(double)) return 1;
    return 0;
}
