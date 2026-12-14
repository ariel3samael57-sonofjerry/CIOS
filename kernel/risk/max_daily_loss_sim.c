#include <stdbool.h>
bool max_daily_loss_cap_sim(int loss, int cap, bool paper_mode) {
    if (!paper_mode) return false;
    return loss <= cap;
}
