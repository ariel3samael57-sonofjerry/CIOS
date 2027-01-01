#include <stdio.h>
#include <string.h>
#include <time.h>

typedef struct {
    char name[64];
    char status[16];
    time_t timestamp;
} EngresLogEntry;

static EngresLogEntry g_log[128];
static int g_log_count = 0;

int seal_engres_log(const char *name, const char *status) {
    if (name == NULL || status == NULL) return -1;
    if (g_log_count >= 128) return -1;
    
    EngresLogEntry *entry = &g_log[g_log_count];
    strncpy(entry->name, name, 63);
    entry->name[63] = '\0';
    strncpy(entry->status, status, 15);
    entry->status[15] = '\0';
    entry->timestamp = time(NULL);
    
    g_log_count++;
    return 0;
}

int seal_engres_get_log(EngresLogEntry *out, int max_entries) {
    if (out == NULL || max_entries <= 0) return -1;
    int count = g_log_count < max_entries ? g_log_count : max_entries;
    for (int i = 0; i < count; i++) {
        out[i] = g_log[i];
    }
    return count;
}

void seal_engres_reset(void) {
    g_log_count = 0;
    memset(g_log, 0, sizeof(g_log));
}

const char *seal_engres_get_status(const char *name) {
    for (int i = 0; i < g_log_count; i++) {
        if (strcmp(g_log[i].name, name) == 0) {
            return g_log[i].status;
        }
    }
    return NULL;
}
