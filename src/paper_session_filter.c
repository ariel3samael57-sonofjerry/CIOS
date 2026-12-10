#include <stdbool.h>
#include <time.h>

bool paper_asia_london_ny_overlap(time_t t) {
    struct tm *tm = gmtime(&t);
    int h = tm->tm_hour;
    return ((h >= 0 && h < 8) || (h >= 7 && h < 16) || (h >= 12 && h < 21));
}
