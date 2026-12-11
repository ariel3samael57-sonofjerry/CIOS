#include <stdbool.h>
#include <string.h>

bool cios_paper_krakenbot_session(const char *sess) {
    if (!sess || !*sess) return false;
    if (strstr(sess, "paper") || strstr(sess, "testnet")) return true;
    return false;
}
int krakenbot_session_filter_utc(int hour) {
    if (hour < 0 || hour > 23) return 0;
    return (hour >= 0 && hour < 24);
}
