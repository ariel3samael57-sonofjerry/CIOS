#include <assert.h>

static int prune_candidates(int *c, int n) {
    int k = 0;
    for (int i = 0; i < n; i++) if (c[i] > 0) c[k++] = c[i];
    return k;
}

int main(void) {
    int c[4] = {0, 2, 0, 3};
    int m = prune_candidates(c, 4);
    assert(m == 2 && c[0] == 2 && c[1] == 3);
    return 0;
}
