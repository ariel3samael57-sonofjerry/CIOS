#include <stdbool.h>

bool krakenbot_paper_session_active(int hour) {
    return hour >= 9 && hour < 16;
}
