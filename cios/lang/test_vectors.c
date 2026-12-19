#include <stdio.h>
#include <stdint.h>

static void emit_add(int64_t a, int64_t b) {
    printf("add %lld %lld %lld\n", (long long)a, (long long)b, (long long)(a + b));
}

static void emit_sub(int64_t a, int64_t b) {
    printf("sub %lld %lld %lld\n", (long long)a, (long long)b, (long long)(a - b));
}

static void emit_mul(int64_t a, int64_t b) {
    printf("mul %lld %lld %lld\n", (long long)a, (long long)b, (long long)(a * b));
}

static void emit_div(int64_t a, int64_t b) {
    if (b == 0) {
        printf("div %lld 0 ERR\n", (long long)a);
    } else {
        printf("div %lld %lld %lld\n", (long long)a, (long long)b, (long long)(a / b));
    }
}

int main(void) {
    emit_add(1, 2);
    emit_add(-1, 1);
    emit_add(0, 0);

    emit_sub(5, 3);
    emit_sub(3, 5);
    emit_sub(0, 0);

    emit_mul(3, 4);
    emit_mul(-2, 5);
    emit_mul(0, 100);

    emit_div(10, 2);
    emit_div(7, 2);
    emit_div(-9, 3);
    emit_div(5, 0);

    return 0;
}
