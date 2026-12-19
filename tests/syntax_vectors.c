/* Minimal syntax test vectors for host CI sweep */
/* Freestanding C11, no libc */

static int g_static = 42;
int g_global = 0;

typedef struct {
    int x;
    int y;
} point_t;

static inline int add(int a, int b)
{
    return a + b;
}

int test_basic(void)
{
    int a = 1;
    int b = 2;
    int c = add(a, b);
    return c == 3 ? 0 : -1;
}

int test_struct(void)
{
    point_t p = { .x = 10, .y = 20 };
    return (p.x == 10 && p.y == 20) ? 0 : -1;
}

int test_static(void)
{
    return g_static == 42 ? 0 : -1;
}

int test_loop(void)
{
    int sum = 0;
    for (int i = 0; i < 10; i++) {
        sum += i;
    }
    return sum == 45 ? 0 : -1;
}

int test_switch(int v)
{
    switch (v) {
    case 0: return 1;
    case 1: return 2;
    default: return 0;
    }
}

void _start(void) {}
/* End of syntax vectors */
