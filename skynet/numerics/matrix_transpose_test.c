#include <stddef.h>

static void transpose(const int *in, int *out, size_t n) {
    for (size_t i = 0; i < n; i++)
        for (size_t j = 0; j < n; j++)
            out[j * n + i] = in[i * n + j];
}

int main(void) {
    int m[4] = {1,2,3,4};
    int t[4];
    transpose(m, t, 2);
    return (t[0]==1 && t[1]==3 && t[2]==2 && t[3]==4) ? 0 : 1;
}
