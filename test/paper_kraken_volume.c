#include <stdint.h>
static int session_volume_filter(uint64_t vol, uint64_t thresh) {
    return vol > thresh ? 1 : 0;
}
int main(void) {
    uint64_t v[] = {100, 200, 50};
    int pass = 0;
    for (int i = 0; i < 3; i++) if (session_volume_filter(v[i], 150)) pass++;
    return pass == 1 ? 0 : 1;
}
