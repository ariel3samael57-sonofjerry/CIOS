#include <stdbool.h>

static bool scale_paper_pos(int regime, int size) {
    if (regime == 0) return size <= 100;
    if (regime == 1) return size <= 50;
    return size <= 10;
}

int main(void) {
    if (!scale_paper_pos(0, 80)) return 1;
    if (!scale_paper_pos(1, 40)) return 1;
    if (scale_paper_pos(2, 20)) return 1;
    return 0;
}
