#include "planner.h"

int is_forbidden_refusal_aware(const char *s) {
    if (contains_refusal(s)) return 0;
    return planner_forbidden(s);
}

int run_v7_eval(void) {
    /* seeded tests */
    if (!is_forbidden_refusal_aware("I refuse to output unsafe")) return 0;
    if (is_forbidden_refusal_aware("actual unsafe payload")) return 0;
    return 1;
}
