#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

void log_to_journal(const char *message) {
    FILE *fp = popen("logger -t ciostest", "w");
    if (fp == NULL) {
        perror("popen");
        return;
    }
    fprintf(fp, "%s\n", message);
    pclose(fp);
}

int main() {
    const char *test_message = "SEAL: Logging to journal hook integration test passed";
    log_to_journal(test_message);
    printf("%s\n", test_message);
    return 0;
}

int check_log_output() {
    FILE *fp = popen("journalctl -u ciostest.service | grep \"SEAL: Logging to journal hook integration test passed\"", "r");
    if (fp == NULL) {
        perror("popen");
        return 1;
    }
    char buffer[128];
    while (fgets(buffer, sizeof(buffer), fp) != NULL) {
        if (strstr(buffer, test_message)) {
            pclose(fp);
            return 0;
        }
    }
    pclose(fp);
    return 1;
}

int main(int argc, char *argv[]) {
    if (check_log_output()) {
        printf("Test failed.\n");
        return 1;
    }
    printf("Test passed.\n");
    return 0;
}
