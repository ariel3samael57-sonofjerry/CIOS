#include <stdbool.h>

static bool align_multi_tf(int *tf1, int *tf2, int len) {
    for (int i = 0; i < len; i++) {
        if (tf1[i] != tf2[i]) return false;
    }
    return true;
}

int main(void) {
    int a[3] = {1, 2, 3};
    int b[3] = {1, 2, 3};
    int c[3] = {1, 2, 4};
    if (!align_multi_tf(a, b, 3)) return 1;
    if (align_multi_tf(a, c, 3)) return 1;
    return 0;
}
