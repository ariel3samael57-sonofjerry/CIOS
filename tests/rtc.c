#include <stdio.h>
#include <time.h>
#include <stdint.h>

static uint8_t bcd_to_dec(uint8_t bcd) {
    return ((bcd & 0xF0) >> 4) * 10 + (bcd & 0x0F);
}

static uint8_t dec_to_bcd(uint8_t dec) {
    return ((dec / 10) << 4) | (dec % 10);
}

int main() {
    struct timespec ts;
    if (clock_gettime(CLOCK_REALTIME, &ts) != 0) {
        perror("clock_gettime");
        return 1;
    }

    time_t now = ts.tv_sec;
    struct tm *tm_info = localtime(&now);

    printf("Current date and time: %s", asctime(tm_info));

    // Convert to BCD
    uint8_t year_bcd = dec_to_bcd(tm_info->tm_year % 100);
    uint8_t month_bcd = dec_to_bcd(tm_info->tm_mon + 1);
    uint8_t day_bcd = dec_to_bcd(tm_info->tm_mday);
    uint8_t hour_bcd = dec_to_bcd(tm_info->tm_hour);
    uint8_t minute_bcd = dec_to_bcd(tm_info->tm_min);
    uint8_t second_bcd = dec_to_bcd(tm_info->tm_sec);

    printf("BCD representation: Year=%02X, Month=%02X, Day=%02X, Hour=%02X, Minute=%02X, Second=%02X\n",
           year_bcd, month_bcd, day_bcd, hour_bcd, minute_bcd, second_bcd);

    // Convert back to decimal
    int year_dec = bcd_to_dec(year_bcd);
    int month_dec = bcd_to_dec(month_bcd);
    int day_dec = bcd_to_dec(day_bcd);
    int hour_dec = bcd_to_dec(hour_bcd);
    int minute_dec = bcd_to_dec(minute_bcd);
    int second_dec = bcd_to_dec(second_bcd);

    printf("Decimal representation: Year=%d, Month=%d, Day=%d, Hour=%d, Minute=%d, Second=%d\n",
           year_dec, month_dec, day_dec, hour_dec, minute_dec, second_dec);

    return 0;
}
