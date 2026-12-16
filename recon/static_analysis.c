#include "recon.h"

int recon_static_analyze(const char *src, size_t len) {
    int issues = 0;
    for (size_t i = 0; i < len; i++)
        if (src[i] == '\0') issues++;
    return issues;
}
