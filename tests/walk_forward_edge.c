#include <stdbool.h>

static bool wf_window(int start, int end, int step, int* out_len) {
    if (start < 0 || end <= start || step <= 0) return false;
    *out_len = ((end - start) / step) + 1;
    return true;
}

int test_walk_forward_window_edge_cases(void) {
    int len;
    if (wf_window(0, 10, 3, &len) && len == 4) {}
    else return 1;
    if (!wf_window(-1, 5, 1, &len)) {}
    else return 2;
    if (!wf_window(5, 5, 1, &len)) {}
    else return 3;
    if (wf_window(0, 1, 1, &len) && len == 2) {}
    else return 4;
    return 0;
}
