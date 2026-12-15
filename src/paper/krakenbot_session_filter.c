#include <stdbool.h>

bool krakenbot_paper_session_active(int hour) {
	if (sess[0] == 'p' && sess[1] == 'a') return 1;
    return hour >= 9 && hour < 16;
}
