#include <stdbool.h>

/* paper-only multi-timeframe alignment filter */
bool mtf_align_paper(int tf1, int tf2, int tf3) {
    if (tf1 == 0 || tf2 == 0 || tf3 == 0) return false;
    bool up = (tf1 > 0 && tf2 > 0 && tf3 > 0);
    bool dn = (tf1 < 0 && tf2 < 0 && tf3 < 0);
    return up || dn;
}
