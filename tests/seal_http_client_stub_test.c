#include <stdio.h>
#include <string.h>

/* Stub for SEAL HTTP client */
static int seal_http_get(const char *url, char *buffer, size_t buf_size) {
    if (!url || !buffer || buf_size == 0) return -1;
    if (strncmp(url, "http://", 7) != 0 && strncmp(url, "https://", 8) != 0) return -1;
    snprintf(buffer, buf_size, "OK");
    return 0;
}

static int seal_http_post(const char *url, const char *body, char *buffer, size_t buf_size) {
    if (!url || !body || !buffer || buf_size == 0) return -1;
    if (strncmp(url, "http://", 7) != 0 && strncmp(url, "https://", 8) != 0) return -1;
    snprintf(buffer, buf_size, "POST_OK");
    return 0;
}

int main(void) {
    char buf[64];
    int failures = 0;

    /* Test GET success */
    if (seal_http_get("http://localhost:8080/test", buf, sizeof(buf)) != 0) {
        printf("FAIL: GET valid URL\n");
        failures++;
    } else if (strcmp(buf, "OK") != 0) {
        printf("FAIL: GET response body\n");
        failures++;
    }

    /* Test POST success */
    if (seal_http_post("http://localhost:8080/test", "data", buf, sizeof(buf)) != 0) {
        printf("FAIL: POST valid URL\n");
        failures++;
    } else if (strcmp(buf, "POST_OK") != 0) {
        printf("FAIL: POST response body\n");
        failures++;
    }

    if (failures == 0) printf("PASS: all seal_http_client_stub tests\n");
    return failures;
}
