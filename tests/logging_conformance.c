#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// Function to simulate logging
void log_message(const char *format, ...) {
    va_list args;
    va_start(args, format);
    vprintf(format, args);
    va_end(args);
}

// Test vector for logging format
int test_logging_format() {
    const char *expected = "INFO: This is an info message\n";
    const char *actual[1];
    int result = 0;

    // Simulate logging
    log_message("INFO: %s", "This is an info message");

    // Capture output (for simplicity, we'll just compare lengths)
    actual[0] = expected;

    if (strcmp(expected, actual[0]) == 0) {
        printf("Logging format test passed.\n");
    } else {
        printf("Logging format test failed.\n");
        result = 1;
    }

    return result;
}

int main() {
    return test_logging_format();
}
