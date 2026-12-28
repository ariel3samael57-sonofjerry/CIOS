#include <stdint.h>
#include <stdio.h>
#include <string.h>

struct gate_eval {
    uint64_t ts;
    uint32_t gate_id;
    int32_t result;
};

static FILE *journal_fp = NULL;

void journal_init(const char *path) {
    if (path == NULL) return;
    journal_fp = fopen(path, "a");
}

void journal_close(void) {
    if (journal_fp) {
        fclose(journal_fp);
        journal_fp = NULL;
    }
}

static void log_gate(struct gate_eval *e) {
    if (!journal_fp || !e) return;
    fprintf(journal_fp, "{\"ts\":%llu,\"gate_id\":%u,\"result\":%d}\n",
            (unsigned long long)e->ts, e->gate_id, e->result);
    fflush(journal_fp);
}
