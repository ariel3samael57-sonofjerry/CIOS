#include <stddef.h>
#include <stdint.h>

typedef struct {
    const char *name;
    const char *version;
    const char *entry;
} seal_manifest_t;

int seal_manifest_parse(const char *data, size_t len, seal_manifest_t *out) {
    if (!data || !out) return -1;

    const char *p = data;
    const char *end = data + len;

    out->name = 0;
    out->version = 0;
    out->entry = 0;

    while (p < end) {
        while (p < end && (*p == ' ' || *p == '\t' || *p == '\n' || *p == '\r')) p++;
        if (p >= end) break;

        const char *key = p;
        while (p < end && *p != ':' && *p != '\n' && *p != '\r') p++;
        if (p >= end || *p != ':') return -1;
        size_t klen = p - key;
        p++;

        while (p < end && (*p == ' ' || *p == '\t')) p++;
        const char *val = p;
        while (p < end && *p != '\n' && *p != '\r') p++;
        size_t vlen = p - val;

        if (klen == 4 && __builtin_memcmp(key, "name", 4) == 0) {
            out->name = val;
        } else if (klen == 7 && __builtin_memcmp(key, "version", 7) == 0) {
            out->version = val;
        } else if (klen == 5 && __builtin_memcmp(key, "entry", 5) == 0) {
            out->entry = val;
        }

        if (p < end && (*p == '\n' || *p == '\r')) p++;
    }

    return out->name ? 0 : -1;
}
#include <stddef.h>

int seal_parse_manifest(const char *buf, size_t len) {
    if (!buf || !len) return -1;
    size_t i = 0;
    while (i < len) {
        if (buf[i] == '\n' || buf[i] == '\r') { i++; continue; }
        if (buf[i] == '#') { while (i < len && buf[i] != '\n') i++; continue; }
        /* minimal key=value */
        while (i < len && buf[i] != '=' && buf[i] != '\n') i++;
        if (i < len && buf[i] == '=') i++;
        while (i < len && buf[i] != '\n') i++;
    }
    return 0;
}
#include <stddef.h>

typedef struct { const char *name; const char *ver; } pkg_manifest;

int seal_parse_manifest(const char *buf, size_t len, pkg_manifest *out) {
    if (!buf || !out || len < 8) return -1;
    out->name = buf;
    out->ver = buf + 4;
    return 0;
}
#include <stddef.h>

int seal_parse_manifest(const char *buf, size_t len) {
    if (!buf || !len) return -1;
    size_t i = 0;
    while (i < len) {
        if (buf[i] == '\n' || buf[i] == '=') {
            if (i + 1 < len && buf[i + 1] == '\n') i++;
        }
        i++;
    }
    return 0;
}
#include <stdint.h>
#include <stddef.h>
#include <string.h>

typedef struct {
    char name[64];
    char version[16];
    char hash[64];
} seal_dep_t;

typedef struct {
    seal_dep_t deps[16];
    size_t count;
} seal_manifest_t;

static int parse_hex(const char *s, size_t len, uint8_t *out) {
    for (size_t i = 0; i < len; i++) {
        char c = s[i];
        int v;
        if (c >= '0' && c <= '9') v = c - '0';
        else if (c >= 'a' && c <= 'f') v = c - 'a' + 10;
        else if (c >= 'A' && c <= 'F') v = c - 'A' + 10;
        else return -1;
        out[i] = (uint8_t)v;
    }
    return 0;
}

static int parse_line(const char *line, seal_dep_t *dep) {
    // Format: name version hash
    const char *p = line;
    const char *end;
    size_t len;

    // Parse name
    end = p;
    while (*end && *end != ' ') end++;
    len = (size_t)(end - p);
    if (len == 0 || len >= sizeof(dep->name)) return -1;
    memcpy(dep->name, p, len);
    dep->name[len] = '\0';
    p = end;

    // Skip space
    if (*p != ' ') return -1;
    p++;

    // Parse version
    end = p;
    while (*end && *end != ' ') end++;
    len = (size_t)(end - p);
    if (len == 0 || len >= sizeof(dep->version)) return -1;
    memcpy(dep->version, p, len);
    dep->version[len] = '\0';
    p = end;

    // Skip space
    if (*p != ' ') return -1;
    p++;

    // Parse hash (hex string)
    end = p;
    while (*end && *end != '\n' && *end != '\r') end++;
    len = (size_t)(end - p);
    if (len == 0 || len > sizeof(dep->hash)) return -1;
    memcpy(dep->hash, p, len);
    dep->hash[len] = '\0';

    return 0;
}

int seal_parse_manifest(const char *data, size_t size, seal_manifest_t *manifest) {
    if (!data || !manifest) return -1;

    manifest->count = 0;

    const char *p = data;
    const char *end = data + size;

    while (p < end) {
        // Skip empty lines
        while (p < end && (*p == '\n' || *p == '\r' || *p == ' ')) p++;
        if (p >= end) break;

        // Find end of line
        const char *line_end = p;
        while (line_end < end && *line_end != '\n' && *line_end != '\r') line_end++;

        size_t line_len = (size_t)(line_end - p);
        if (line_len == 0) {
            p = line_end;
            continue;
        }

        // Skip comment lines
        if (*p == '#') {
            p = line_end;
            continue;
        }

        if (manifest->count >= 16) return -1;

        seal_dep_t dep;
        memset(&dep, 0, sizeof(dep));

        // Create a temporary buffer for the line
        char line_buf[256];
        if (line_len >= sizeof(line_buf)) return -1;
        memcpy(line_buf, p, line_len);
        line_buf[line_len] = '\0';

        if (parse_line(line_buf, &dep) != 0) {
            p = line_end;
            continue;
        }

        manifest->deps[manifest->count++] = dep;
        p = line_end;
    }

    return 0;
}

const seal_dep_t *seal_find_dep(const seal_manifest_t *manifest, const char *name) {
    if (!manifest || !name) return NULL;

    for (size_t i = 0; i < manifest->count; i++) {
        if (strcmp(manifest->deps[i].name, name) == 0) {
            return &manifest->deps[i];
        }
    }
    return NULL;
}

int seal_verify_dep_hash(const seal_dep_t *dep, const uint8_t *hash, size_t hash_len) {
    if (!dep || !hash) return -1;

    size_t dep_hash_len = strlen(dep->hash);
    if (dep_hash_len != hash_len * 2) return -1;

    uint8_t parsed_hash[64];
    if (parse_hex(dep->hash, hash_len, parsed_hash) != 0) return -1;

    return memcmp(parsed_hash, hash, hash_len) == 0 ? 0 : -1;
}
