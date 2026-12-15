#include <stdbool.h>

bool multi_timeframe_align(int* tf1, int* tf2, int len) {
    for (int i = 0; i < len; i++) {
        if (tf1[i] != tf2[i]) return false;
    }
    return true;
}

int main(void) {
    int a[] = {1,2,3}; int b[] = {1,2,3};
    return multi_timeframe_align(a, b, 3) ? 0 : 1;
}
