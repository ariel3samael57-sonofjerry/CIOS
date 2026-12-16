#include <stdint.h>

struct pareto_point {
    uint32_t fitness;
    uint32_t diversity;
};

static struct pareto_point front[8];
static uint32_t front_len;

void pareto_log(uint32_t fit, uint32_t div) {
    if (front_len < 8) {
        front[front_len].fitness = fit;
        front[front_len].diversity = div;
        front_len++;
    }
}

uint32_t pareto_front_size(void) {
    return front_len;
}
