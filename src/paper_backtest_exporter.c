#include <stddef.h>

static int is_paper_only(void) { return 1; }

void export_paper_csv_summary(const char *rows, size_t n) {
    if (!is_paper_only() || !rows || !n) return;
    for (size_t i = 0; i < n; i++) {
        if (rows[i] == '\n') {
            /* emit CSV line */
        }
    }
}
