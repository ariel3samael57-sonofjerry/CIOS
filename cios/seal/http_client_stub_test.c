#include <stdio.h>
#include <string.h>
#include <stdlib.h>

typedef struct {
    int status;
    char body[256];
} seal_http_response_t;

static int seal_http_get_stub(const char *url, seal_http_response_t *resp) {
    if (!url || !resp) return -1;
    if (strncmp(url, "http://", 7) != 0) return -1;
    resp->status = 200;
    snprintf(resp->body, sizeof(resp->body), "stub:%s", url);
    return 0;
}

int main(void) {
    seal_http_response_t resp;
    int failures = 0;

    if (seal_http_get_stub("http://localhost:8080/test", &resp) != 0) {
        printf("FAIL: valid url returned error\n");
        failures++;
    } else if (resp.status != 200) {
        printf("FAIL: expected status 200, got %d\n", resp.status);
        failures++;
    } else if (strcmp(resp.body, "stub:http://localhost:8080/test") != 0) {
        printf("FAIL: unexpected body\n");
        failures++;
    }

    if (seal_http_get_stub("ftp://invalid", &resp) == 0) {
        printf("FAIL: invalid scheme accepted\n");
        failures++;
    }

    if (seal_http_get_stub(NULL, &resp) == 0) {
        printf("FAIL: null url accepted\n");
        failures++;
    }

    if (failures == 0) {
        printf("PASS: all seal http client stub tests passed\n");
        return 0;
    }
    return 1;
}
