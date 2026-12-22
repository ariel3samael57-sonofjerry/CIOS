#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "seal_logging_journal.h"

void test_seal_logging_journal() {
    // Initialize the journal
    if (!seal_logging_journal_init()) {
        fprintf(stderr, "Failed to initialize seal logging journal\n");
        exit(EXIT_FAILURE);
    }

    // Log some messages
    seal_logging_journal_log("INFO", "This is an info message");
    seal_logging_journal_log("WARNING", "This is a warning message");
    seal_logging_journal_log("ERROR", "This is an error message");

    // Check if the log files were created
    if (!seal_logging_journal_check_logs()) {
        fprintf(stderr, "Log files were not created as expected\n");
        exit(EXIT_FAILURE);
    }

    // Clean up the journal
    if (!seal_logging_journal_cleanup()) {
        fprintf(stderr, "Failed to clean up seal logging journal\n");
        exit(EXIT_FAILURE);
    }

    printf("All tests passed successfully\n");
}

int main() {
    test_seal_logging_journal();
    return 0;
}
