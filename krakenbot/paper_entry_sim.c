#include <stdbool.h>

bool paper_krakenbot_entry_sim(double adx, double threshold, bool is_paper) {
    if (!is_paper) return false;
    if (adx <= threshold) return false;
    return true;
}
