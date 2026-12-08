#include <stddef.h>

static int recon_format(const char *in, char *out, size_t n)
{
    if (!in || !out || n == 0) return -1;
    size_t i = 0;
    while (in[i] && i < n-1) { out[i] = in[i]; i++; }
    out[i] = 0;
    return 0;
}

/* test_vectors */
static const struct { const char *in; const char *expect; } tv[] = {
    {"abc", "abc"},
    {"", ""},
    {NULL, NULL}
};
