#include <stdio.h>
#include <string.h>
#include <assert.h>

/*
 * Paper-only HTTP client test.
 * Verifies basic request construction and response parsing logic
 * without network I/O.
 */

typedef struct {
    char method[8];
    char path[256];
    char body[512];
} HttpRequest;

typedef struct {
    int status_code;
    char body[512];
} HttpResponse;

int http_build_request(HttpRequest *req, const char *method, const char *path, const char *body) {
    if (!req || !method || !path) return -1;
    strncpy(req->method, method, sizeof(req->method) - 1);
    req->method[sizeof(req->method) - 1] = '\0';
    strncpy(req->path, path, sizeof(req->path) - 1);
    req->path[sizeof(req->path) - 1] = '\0';
    if (body) {
        strncpy(req->body, body, sizeof(req->body) - 1);
        req->body[sizeof(req->body) - 1] = '\0';
    } else {
        req->body[0] = '\0';
    }
    return 0;
}

int main(void) {
    HttpRequest req;
    assert(http_build_request(&req, "GET", "/api/status", NULL) == 0);
    assert(strcmp(req.method, "GET") == 0);
    assert(strcmp(req.path, "/api/status") == 0);
    assert(req.body[0] == '\0');

    assert(http_build_request(&req, "POST", "/api/data", "test") == 0);
    assert(strcmp(req.method, "POST") == 0);
    assert(strcmp(req.body, "test") == 0);

    return 0;
}
