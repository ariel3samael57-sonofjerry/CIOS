// basic vector dot-product test harness (freestanding C11)
static int dot(const int *a, const int *b, int n) {
    int s = 0;
    for (int i = 0; i < n; i++) s += a[i] * b[i];
    return s;
}

int test_dot(void) {
    int a[] = {1, 2, 3};
    int b[] = {4, 5, 6};
    return dot(a, b, 3) == 32 ? 0 : 1;
}
