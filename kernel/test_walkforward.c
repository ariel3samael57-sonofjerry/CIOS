#include "cios.h"

int walkforward_paper_session(const char *strategy, int sessions) {
    if (!strategy || sessions <= 0) return -1;
    for (int s = 0; s < sessions; s++) {
        if (session_filter_active(s) && paper_validate_step(strategy, s) != 0)
            return -2;
    }
    return 0;
}
