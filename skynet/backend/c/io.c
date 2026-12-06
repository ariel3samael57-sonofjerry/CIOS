/*
 * Minimal C backend for Skynet
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int skynet_backend_init() {
    printf("Skynet C backend initialized\n");
    return 0;
}

void skynet_backend_shutdown() {
    printf("Skynet C backend shutdown\n");
}

int skynet_backend_run(const char* config) {
    printf("Running Skynet C backend with config: %s\n", config);
    return 0;
}

const char* skynet_backend_get_version() {
    return "0.1.0";
}

int skynet_backend_set_log_level(int level) {
    printf("Setting log level to: %d\n", level);
    return 0;
}
