#include <stdint.h>

static const struct {
    const char *name;
    const uint8_t wire[16];
} tests[] = {
    {"example.com", {7,'e','x','a','m','p','l','e',3,'c','o','m',0}},
    {"a.b.c", {1,'a',1,'b',1,'c',0}},
};
