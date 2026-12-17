#include <stddef.h>

/* Recon language formatter skeleton */
size_t recon_format(char *dst, size_t dstsz, const char *src)
{
	if (!dst || !src || dstsz == 0) return 0;
	size_t i = 0;
	while (src[i] && i + 1 < dstsz) {
		dst[i] = src[i];
		i++;
	}
	dst[i] = '\0';
	return i;
}

/* unit test */
int recon_format_test(void)
{
	char buf[8];
	return recon_format(buf, sizeof buf, "abc") == 3;
}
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
