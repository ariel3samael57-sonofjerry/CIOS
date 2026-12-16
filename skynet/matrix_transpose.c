#include <stddef.h>
void transpose(int *m, size_t n) {
void transpose(int *m, int *t, int r, int c) {
    for (int i = 0; i < r; i++)
        for (int j = 0; j < c; j++)
            t[j * r + i] = m[i * c + j];
}

int main(void) {
    int m[6] = {1,2,3,4,5,6};
    int t[6];
    transpose(m, t, 2, 3);
    for (int i = 0; i < 6; i++) printf("%d ", t[i]);
    printf("\n");
    return 0;
}

  for (size_t i = 0; i < n; i++)
    for (size_t j = i + 1; j < n; j++) {
      int t = m[i * n + j];
      m[i * n + j] = m[j * n + i];
      m[j * n + i] = t;
    }
}
static int tv_in[] = {1,2,3,4};
static int tv_out[] = {1,3,2,4};
void skynet_transpose(const int *in, int *out, int r, int c) {
    for (int i = 0; i < r; i++)
        for (int j = 0; j < c; j++)
            out[j * r + i] = in[i * c + j];
}
