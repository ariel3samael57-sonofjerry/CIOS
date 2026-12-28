#include <stdint.h>
#include <stddef.h>

typedef enum {
    PROG_CORE = 0,
    PROG_GUI,
    PROG_DEV,
    PROG_MEDIA,
    PROG_OFFICE,
    PROG_BROWSER
} prog_category_t;

typedef struct {
    const char *name;
    const char *source;
    prog_category_t category;
    int priority;
    int ported;
} prog_entry_t;

static const prog_entry_t catalog[] = {
    {"sh", "bash", PROG_CORE, 1, 1},
    {"ls", "coreutils", PROG_CORE, 1, 1},
    {"cat", "coreutils", PROG_CORE, 1, 1},
    {"grep", "coreutils", PROG_CORE, 2, 1},
    {"vim", "vim", PROG_DEV, 3, 0},
    {"gcc", "gcc", PROG_DEV, 3, 0},
    {"firefox", "firefox", PROG_BROWSER, 4, 0},
    {"gimp", "gimp", PROG_MEDIA, 5, 0},
    {"libreoffice", "libreoffice", PROG_OFFICE, 6, 0},
    {"xterm", "xterm", PROG_GUI, 7, 0}
};

static size_t catalog_size(void) {
    return sizeof(catalog) / sizeof(catalog[0]);
}

int prog_find(const char *name, const prog_entry_t **out) {
    if (!name || !out) return -1;
    size_t n = catalog_size();
    for (size_t i = 0; i < n; i++) {
        size_t len = 0;
        while (name[len] && catalog[i].name[len]) {
            if (name[len] != catalog[i].name[len]) break;
            len++;
        }
        if (name[len] == '\0' && catalog[i].name[len] == '\0') {
            *out = &catalog[i];
            return 0;
        }
    }
    return -1;
}

int prog_list_by_priority(prog_entry_t *buf, size_t buf_size, size_t *count) {
    if (!buf || !count) return -1;
    size_t n = catalog_size();
    if (n > buf_size) n = buf_size;
    for (size_t i = 0; i < n; i++) {
        buf[i] = catalog[i];
    }
    for (size_t i = 0; i < n; i++) {
        for (size_t j = i + 1; j < n; j++) {
            if (buf[j].priority < buf[i].priority) {
                prog_entry_t tmp = buf[i];
                buf[i] = buf[j];
                buf[j] = tmp;
            }
        }
    }
    *count = n;
    return 0;
}

int prog_count_unported(void) {
    size_t n = catalog_size();
    int count = 0;
    for (size_t i = 0; i < n; i++) {
        if (!catalog[i].ported) count++;
    }
    return count;
}

int prog_get_category_name(prog_category_t cat, const char **out) {
    if (!out) return -1;
    switch (cat) {
        case PROG_CORE: *out = "core"; break;
        case PROG_GUI: *out = "gui"; break;
        case PROG_DEV: *out = "dev"; break;
        case PROG_MEDIA: *out = "media"; break;
        case PROG_OFFICE: *out = "office"; break;
        case PROG_BROWSER: *out = "browser"; break;
        default: return -1;
    }
    return 0;
}

int prog_mark_ported(const char *name) {
    if (!name) return -1;
    size_t n = catalog_size();
    for (size_t i = 0; i < n; i++) {
        size_t len = 0;
        while (name[len] && catalog[i].name[len]) {
            if (name[len] != catalog[i].name[len]) break;
            len++;
        }
        if (name[len] == '\0' && catalog[i].name[len] == '\0') {
            catalog[i].ported = 1;
            return 0;
        }
    }
    return -1;
}

int prog_get_stats(int *total, int *ported, int *unported) {
    if (!total || !ported || !unported) return -1;
    size_t n = catalog_size();
    int p = 0;
    for (size_t i = 0; i < n; i++) {
        if (catalog[i].ported) p++;
    }
    *total = (int)n;
    *ported = p;
    *unported = (int)n - p;
    return 0;
}

int prog_validate_catalog(void) {
    size_t n = catalog_size();
    for (size_t i = 0; i < n; i++) {
        if (!catalog[i].name || !catalog[i].source) return -1;
        if (catalog[i].priority < 1 || catalog[i].priority > 100) return -1;
        if (catalog[i].category < 0 || catalog[i].category > 5) return -1;
    }
    return 0;
}

int prog_search_by_source(const char *source, prog_entry_t *buf, size_t buf_size, size_t *count) {
    if (!source || !buf || !count) return -1;
    size_t n = catalog_size();
    size_t found = 0;
    for (size_t i = 0; i < n && found < buf_size; i++) {
        size_t len = 0;
        while (source[len] && catalog[i].source[len]) {
            if (source[len] != catalog[i].source[len]) break;
            len++;
        }
        if (source[len] == '\0' && catalog[i].source[len] == '\0') {
            buf[found] = catalog[i];
            found++;
        }
    }
    *count = found;
    return 0;
}
