#include <stdbool.h>

bool wf_monthly_rebalance(int cur_month, int last_month) {
    if (cur_month != last_month) {
        return true;
    }
    return false;
}
