#include <stddef.h>

size_t strlen(const char *s);
int strcmp(const char *s1, const char *s2);
char *strncpy(char *dest, const char *src, size_t n);

static int fail(const char *msg) {
    /* simple output via write not available; assume host test runner */
    return 1;
}

int main(void) {
    /* strlen */
    if (strlen("") != 0) return 1;
    if (strlen("a") != 1) return 1;
    if (strlen("longer string here") != 18) return 1;

    /* strcmp */
    if (strcmp("abc", "abc") != 0) return 1;
    if (strcmp("ab", "abc") >= 0) return 1;
    if (strcmp("abc", "ab") <= 0) return 1;
    if (strcmp("b", "a") <= 0) return 1;
    {
        char s1[2] = { (char)0xFF, 0 };
        if (strcmp(s1, "a") <= 0) return 1;
    }

    /* strncpy */
    {
        char d[4] = { 'x','x','x','x' };
        strncpy(d, "ab", 3);
        if (d[0] != 'a' || d[1] != 'b' || d[2] != 0 || d[3] != 'x') return 1;
    }
    {
        char d[3] = { 'x','x','x' };
        strncpy(d, "abc", 3);
        if (d[0] != 'a' || d[1] != 'b' || d[2] != 'c') return 1;
    }
    {
        char d[3] = { 'x','x','x' };
        strncpy(d, "abcdef", 3);
        if (d[0] != 'a' || d[1] != 'b' || d[2] != 'c') return 1;
    }
    {
        char d[2] = { 'x','x' };
        strncpy(d, "ab", 0);
        if (d[0] != 'x' || d[1] != 'x') return 1;
    }

    return 0;
}
