#include <stdint.h>
#include <stdio.h>

typedef struct {
    int32_t n;
    int64_t a[4][4];
    int64_t inv[4][4];
} InvertVec;

static const InvertVec vectors[] = {
    {
        .n = 2,
        .a = {{2, 1}, {1, 3}, {0, 0}, {0, 0}},
        .inv = {{9, -3}, {-1, 2}, {0, 0}, {0, 0}}
    },
    {
        .n = 3,
        .a = {{1, 2, 3}, {0, 1, 4}, {5, 6, 0}, {0, 0, 0}},
        .inv = {{-24, 18, 5}, {20, -15, -4}, {-5, 4, 1}, {0, 0, 0}}
    }
};

int main(void) {
    for (size_t i = 0; i < sizeof(vectors)/sizeof(vectors[0]); i++) {
        const InvertVec *v = &vectors[i];
        for (int r = 0; r < v->n; r++) {
            for (int c = 0; c < v->n; c++) {
                int64_t sum = 0;
                for (int k = 0; k < v->n; k++) {
                    sum += v->a[r][k] * v->inv[k][c];
                }
                int64_t expected = (r == c) ? 1 : 0;
                if (sum != expected) {
                    printf("FAIL vec %zu at [%d][%d]: got %lld expected %lld\n",
                           i, r, c, (long long)sum, (long long)expected);
                    return 1;
                }
            }
        }
    }
    printf("PASS %zu vectors\n", sizeof(vectors)/sizeof(vectors[0]));
    return 0;
}
