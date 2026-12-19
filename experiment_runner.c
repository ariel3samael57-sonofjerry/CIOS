/* CIOS experiment runner skeleton - freestanding C11 */
#include <stddef.h>
#include <stdint.h>

typedef struct {
    const char *name;
    int (*run)(void);
} experiment_t;

static int experiment_hello(void) {
    return 0;
}

static const experiment_t experiments[] = {
    {"hello", experiment_hello},
};

static const size_t experiment_count = sizeof(experiments) / sizeof(experiments[0]);

int main(void) {
    for (size_t i = 0; i < experiment_count; i++) {
        const experiment_t *exp = &experiments[i];
        int result = exp->run();
        (void)result;
    }
    return 0;
}
