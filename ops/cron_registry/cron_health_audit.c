#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

typedef struct {
    char *owner;
    char *purpose;
    time_t last_run;
    time_t next_run;
    int health;
} CronEntry;

void print_cron_entry(CronEntry *entry) {
    printf("Owner: %s\n", entry->owner);
    printf("Purpose: %s\n", entry->purpose);
    printf("Last Run: %s", ctime(&entry->last_run));
    printf("Next Run: %s", ctime(&entry->next_run));
    printf("Health: %d\n", entry->health);
}

int main() {
    // Example data
    CronEntry entries[] = {
        {"user1", "backup", time(NULL) - 3600, time(NULL) + 3600, 1},
        {"user2", "update", time(NULL) - 7200, time(NULL) + 7200, 1},
        {"user1", "backup", time(NULL) - 3600, time(NULL) + 3600, 1}, // Duplicate
        {"user3", "cleanup", time(NULL) - 10800, time(NULL) + 10800, 1},
    };
    int num_entries = sizeof(entries) / sizeof(entries[0]);

    printf("Cron Registry Health Audit:\n");
    for (int i = 0; i < num_entries; i++) {
        print_cron_entry(&entries[i]);
        printf("\n");
    }

    return 0;
}
