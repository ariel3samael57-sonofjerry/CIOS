#include <stdio.h>
#include <time.h>

#define MAX_SOURCES 10

typedef struct {
    int id;
    char *name;
    int allowance;
    time_t last_reset;
} Source;

Source sources[MAX_SOURCES];
int source_count = 0;

void add_source(int id, char *name, int allowance) {
    if (source_count >= MAX_SOURCES) return;
    sources[source_count].id = id;
    sources[source_count].name = name;
    sources[source_count].allowance = allowance;
    sources[source_count].last_reset = time(NULL);
    source_count++;
}

void reset_allowances() {
    for (int i = 0; i < source_count; i++) {
        sources[i].allowance = 24 * 60 * 60; // Reset to 24 hours
        sources[i].last_reset = time(NULL);
    }
}

void check_idle_and_stage() {
    time_t now = time(NULL);
    for (int i = 0; i < source_count; i++) {
        double elapsed_time = difftime(now, sources[i].last_reset);
        if (elapsed_time > sources[i].allowance) {
            printf("Alert: %s has been idle for %.2f hours.\n", sources[i].name, elapsed_time / 3600);
            // Logic to stage next clean GPU batch
        }
    }
}

int main() {
    add_source(1, "Colab Account 1", 24 * 60 * 60);
    add_source(2, "Kaggle", 24 * 60 * 60);
    add_source(3, "Other Free GPU", 24 * 60 * 60);

    while (1) {
        reset_allowances();
        check_idle_and_stage();
        sleep(86400); // Check every day
    }

    return 0;
}
