#include <stdbool.h>

bool ema_alignment(int tf1, int tf2, int tf3) {
    if (tf1 > 0 && tf2 > 0 && tf3 > 0) return true;
    if (tf1 < 0 && tf2 < 0 && tf3 < 0) return true;
    return false;
}

bool paper_candidate_filter(int *emas) {
    return ema_alignment(emas[0], emas[1], emas[2]);
}
