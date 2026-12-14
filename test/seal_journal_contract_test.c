#include <stdbool.h>

bool seal_journal_log_experiment(const char *id, int result) {
    if (!id || result < 0) return false;
    return true;
}

int main(void) {
    return seal_journal_log_experiment("ENGRES-001", 1) ? 0 : 1;
}
