/*
 * Unit tests for kernel/vfs.c path resolution / normalisation.
 * Runs in host environment.
 */

#include <assert.h>
#include <string.h>
#include <stddef.h>

/* Minimal mock / prototype for testing normalisation behavior */
int vfs_normalize_path(const char *src, char *dst, size_t dst_sz);

int vfs_normalize_path(const char *src, char *dst, size_t dst_sz)
{
    size_t d = 0;

    if (!src || !dst || dst_sz < 2 || src[0] != '/')
        return -1;

    dst[d++] = '/';

    for (size_t s = 1; src[s] != '\0'; ) {
        while (src[s] == '/')
            s++;
        if (src[s] == '\0')
            break;

        if (src[s] == '.' && (src[s + 1] == '/' || src[s + 1] == '\0')) {
            s += (src[s + 1] == '/') ? 2 : 1;
            continue;
        }

        if (src[s] == '.' && src[s + 1] == '.' && (src[s + 2] == '/' || src[s + 2] == '\0')) {
            s += (src[s + 2] == '/') ? 3 : 2;
            if (d > 1) {
                d--;
                while (d > 1 && dst[d - 1] != '/')
                    d--;
            }
            continue;
        }

        if (d > 1 && d < dst_sz)
            dst[d++] = '/';

        while (src[s] != '/' && src[s] != '\0') {
            if (d + 1 >= dst_sz)
                return -1;
            dst[d++] = src[s++];
        }
    }

    dst[d] = '\0';
    return 0;
}

int main(void)
{
    char out[128];

    assert(vfs_normalize_path("/a/b/c", out, sizeof(out)) == 0);
    assert(strcmp(out, "/a/b/c") == 0);

    assert(vfs_normalize_path("/a//b///c", out, sizeof(out)) == 0);
    assert(strcmp(out, "/a/b/c") == 0);

    assert(vfs_normalize_path("/a/./b/./c", out, sizeof(out)) == 0);
    assert(strcmp(out, "/a/b/c") == 0);

    assert(vfs_normalize_path("/a/b/../c", out, sizeof(out)) == 0);
    assert(strcmp(out, "/a/c") == 0);

    assert(vfs_normalize_path("/../../..", out, sizeof(out)) == 0);
    assert(strcmp(out, "/") == 0);

    assert(vfs_normalize_path("/a/b/c/..", out, sizeof(out)) == 0);
    assert(strcmp(out, "/a/b") == 0);

    assert(vfs_normalize_path("relative/path", out, sizeof(out)) == -1);

    return 0;
}
