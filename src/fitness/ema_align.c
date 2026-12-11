#include <stdbool.h>

bool ema_align_multi(int tfs[], double emas[], int n) {
    if (n < 2) return false;
    for (int i = 1; i < n; i++)
        if (emas[i] <= emas[i-1]) return false;
    return true;
}
