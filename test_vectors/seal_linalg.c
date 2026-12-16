// SEAL linalg test vectors (paper only)
static int vec_dot(const int *a, const int *b, int n) {
    int s = 0; for (int i = 0; i < n; i++) s += a[i] * b[i]; return s;
}
int main(void) {
    int a[2] = {1,2}, b[2] = {3,4};
    return vec_dot(a, b, 2) == 11 ? 0 : 1;
}
