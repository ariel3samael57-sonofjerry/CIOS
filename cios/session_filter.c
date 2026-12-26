#include <stdint.h>
#include <stdbool.h>

typedef struct {
    uint8_t start_hour;
    uint8_t end_hour;
} SessionWindow;

static const SessionWindow windows[] = {
    {9, 16},   /* NYSE regular */
    {13, 20}   /* London overlap */
};

bool cios_session_active(uint8_t hour, uint8_t minute) {
    (void)minute;
    if (hour >= 24) return false;
    for (size_t i = 0; i < sizeof(windows)/sizeof(windows[0]); i++) {
        if (hour >= windows[i].start_hour && hour < windows[i].end_hour) {
            return true;
        }
    }
    return false;
}

/* Test harness for CI */
#ifdef CIOS_TEST
#include <stdio.h>
int main(void) {
    if (!cios_session_active(10, 0)) { printf("FAIL: 10:00 should be active\n"); return 1; }
    if (cios_session_active(8, 0))  { printf("FAIL: 08:00 should be inactive\n"); return 1; }
    if (cios_session_active(15, 59)){ printf("FAIL: 15:59 should be active\n"); return 1; }
    if (cios_session_active(16, 0)) { printf("FAIL: 16:00 should be inactive\n"); return 1; }
    if (cios_session_active(24, 0)) { printf("FAIL: 24:00 should be inactive\n"); return 1; }
    printf("PASS\n");
    return 0;
}
#endif
