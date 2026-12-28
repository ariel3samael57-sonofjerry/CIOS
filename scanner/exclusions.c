// Exclusion rules for code scanner: ignore scratch, archive, generated trees.
// Paths are relative to repository root.
static const char *excluded_prefixes[] = {
    "scratch/",
    "archive/",
    "generated/",
    NULL
};

// Returns 1 if the given path should be excluded from scanning, 0 otherwise.
int scanner_is_excluded(const char *path) {
    const char **p = excluded_prefixes;
    while (*p) {
        const char *prefix = *p;
        size_t len = 0;
        while (prefix[len] && path[len] && prefix[len] == path[len]) {
            len++;
        }
        if (prefix[len] == '\0' && (path[len] == '/' || path[len] == '\0')) {
            return 1;
        }
        p++;
    }
    return 0;
}

// Integration point: call scanner_is_excluded() before processing a file.
