#include <assert.h>
static int agg_mtf(int* s, int n) {
    int r = 0; for (int i = 0; i < n; i++) r += s[i]; return r / n;
}
static void test_mtf_agg(void) {
    int sig[3] = {10, 20, 30};
    assert(agg_mtf(sig, 3) == 20);
    int sig2[2] = {-5, 5};
    assert(agg_mtf(sig2, 2) == 0);
}
int main(void) {
    test_mtf_agg();
    return 0;
}
