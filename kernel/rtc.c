#include <stdint.h>
#include <stddef.h>
#include <sys/time.h>

static uint8_t cmos_read(uint8_t reg) {
    outb(0x70, reg);
    return inb(0x71);
}

int rtc_get_time(struct timespec *ts) {
    uint8_t sec = cmos_read(0x00);
    uint8_t min = cmos_read(0x02);
    uint8_t hour = cmos_read(0x04);
    uint8_t day = cmos_read(0x07);
    uint8_t month = cmos_read(0x08);
    uint8_t year = cmos_read(0x09);

    ts->tv_sec = ((year + 2000) << 16) | (month << 8) | (day << 5) | (hour << 3) | (min << 1) | (sec >> 7);
    ts->tv_nsec = ((sec & 0x7F) * 1000000000ULL) / 60;

    return 0;
}

int nanosleep(const struct timespec *req, struct timespec *rem) {
    // Placeholder implementation
    return 0;
}

int clock_gettime(clockid_t clk_id, struct timespec *tp) {
    if (clk_id != CLOCK_REALTIME) {
        return -1;
    }
    return rtc_get_time(tp);
}
