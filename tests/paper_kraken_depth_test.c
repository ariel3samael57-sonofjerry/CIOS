#include <assert.h>
static int depth_levels[4] = {10, 50, 100, 500};
static int simulate_depth(int levels) {
    int sum = 0;
    for (int i = 0; i < 4; i++) if (depth_levels[i] <= levels) sum += depth_levels[i];
    return sum ? sum : -1;
}
int main(void) {
    assert(simulate_depth(100) == 160);
    assert(simulate_depth(5) == -1);
    return 0;
}
