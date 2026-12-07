#include <stdio.h>
#include <time.h>

#define MAX_WAVE_BUDGET 25
#define WINDOW_SIZE_SECONDS 1800
#define DAILY_CAP 1200

typedef struct {
    time_t opened_at;
    int count;
} OpenRecord;

OpenRecord open_records[MAX_WAVE_BUDGET];
int record_count = 0;

int get_current_window() {
    return (int)(time(NULL) / WINDOW_SIZE_SECONDS);
}

void add_open_record(time_t opened_at) {
    int current_window = get_current_window();
    for (int i = 0; i < record_count; i++) {
        if (open_records[i].opened_at == opened_at && open_records[i].count > 0) {
            open_records[i].count++;
            return;
        }
    }
    if (record_count < MAX_WAVE_BUDGET) {
        open_records[record_count].opened_at = opened_at;
        open_records[record_count].count = 1;
        record_count++;
    }
}

int check_wave_budget() {
    int current_window = get_current_window();
    int total_opens = 0;
    for (int i = 0; i < record_count; i++) {
        if (open_records[i].opened_at == current_window) {
            total_opens += open_records[i].count;
        }
    }
    return total_opens <= MAX_WAVE_BUDGET;
}

int check_daily_cap() {
    time_t midnight = time(NULL) - (time(NULL) % (24 * 3600));
    int total_opens = 0;
    for (int i = 0; i < record_count; i++) {
        if (open_records[i].opened_at >= midnight) {
            total_opens += open_records[i].count;
        }
    }
    return total_opens <= DAILY_CAP;
}

int should_open_pr(time_t opened_at) {
    if (!check_wave_budget()) {
        return 0;
    }
    if (!check_daily_cap()) {
        return 0;
    }
    add_open_record(opened_at);
    return 1;
}
