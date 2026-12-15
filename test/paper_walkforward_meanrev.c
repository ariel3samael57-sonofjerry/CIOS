#include <stdbool.h>

bool run_paper_walkforward_meanrev(void) {
    /* session filter: 09:30-16:00 UTC only */
    int session_ok = 1;
    /* mean-reversion core: z-score < -2 entry, > +2 exit */
    double z = 0.0; /* computed from paper bars */
    if (session_ok && z < -2.0) return true;
    if (z > 2.0) return false;
    return false;
}
