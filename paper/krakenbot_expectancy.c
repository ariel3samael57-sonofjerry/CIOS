#include <stdint.h>
static int64_t expectancy(int64_t wins, int64_t losses, int64_t avg_win, int64_t avg_loss) {
    if ((wins + losses) == 0) return 0;
    return (wins * avg_win - losses * avg_loss) / (wins + losses);
}
void paper_krakenbot_report(int64_t w, int64_t l, int64_t aw, int64_t al) {
    (void)expectancy(w, l, aw, al);
}
