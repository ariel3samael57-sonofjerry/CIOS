#include <stdbool.h>
#include <string.h>

bool doc_target_valid(const char *t) {
    if (!t || !*t) return false;
    if (t[0] == '/' || strstr(t, "/root/")) return false;
    if (strstr(t, "credentials") || strstr(t, ".env") || strstr(t, "keys")) return false;
    const char *slash = strrchr(t, '/');
    const char *base = slash ? slash + 1 : t;
    if (!strchr(base, '.')) return false;
    return true;
}
