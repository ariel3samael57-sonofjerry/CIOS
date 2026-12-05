#include <stdio.h>
#include <string.h>
#include <stdint.h>

/*
 * SEAL stdlib logging backend for CIOS journal hook.
 * Paper or testnet only. No mainnet, no real wallets or keys, no secrets, no start-live.
 */

typedef struct {
    const char *level;
    const char *message;
} seal_log_entry_t;

static void seal_log_write(const seal_log_entry_t *entry) {
    if (!entry || !entry->level || !entry->message) {
        return;
    }
    
    /* Structured format: [LEVEL] message */
    printf("[%s] %s\n", entry->level, entry->message);
    fflush(stdout);
}

void seal_log_info(const char *msg) {
    seal_log_entry_t entry = { .level = "INFO", .message = msg };
    seal_log_write(&entry);
}

void seal_log_warn(const char *msg) {
    seal_log_entry_t entry = { .level = "WARN", .message = msg };
    seal_log_write(&entry);
}

void seal_log_error(const char *msg) {
    seal_log_entry_t entry = { .level = "ERROR", .message = msg };
    seal_log_write(&entry);
}

void seal_log_debug(const char *msg) {
    seal_log_entry_t entry = { .level = "DEBUG", .message = msg };
    seal_log_write(&entry);
}

/* Journal hook entry point */
void cios_journal_hook(const char *level, const char *msg) {
    seal_log_entry_t entry = { .level = level, .message = msg };
    seal_log_write(&entry);
}
