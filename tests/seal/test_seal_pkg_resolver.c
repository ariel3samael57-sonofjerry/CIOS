/* Freestanding SEAL package resolver test for hosted manifests */

typedef unsigned long size_t;

static int cios_memcmp(const void *s1, const void *s2, size_t n) {
    const unsigned char *p1 = (const unsigned char *)s1;
    const unsigned char *p2 = (const unsigned char *)s2;
    for (size_t i = 0; i < n; i++) {
        if (p1[i] != p2[i]) return p1[i] - p2[i];
    }
    return 0;
}

static size_t cios_strlen(const char *s) {
    size_t len = 0;
    while (s[len]) len++;
    return len;
}

struct seal_pkg_manifest {
    const char *name;
    const char *version;
    const char *hash;
};

static const struct seal_pkg_manifest hosted_index[] = {
    {"seal-core", "0.1.0", "sha256:4a5b6c"},
    {"seal-crypto", "0.2.1", "sha256:7d8e9f"},
    {"seal-net", "0.1.4", "sha256:1a2b3c"},
    {0, 0, 0}
};

static int seal_resolve_hosted_pkg(const char *name, const char *req_version, const char **out_hash) {
    if (!name || !req_version || !out_hash) return -1;
    for (size_t i = 0; hosted_index[i].name != 0; i++) {
        size_t nlen = cios_strlen(hosted_index[i].name);
        if (nlen == cios_strlen(name) && cios_memcmp(hosted_index[i].name, name, nlen) == 0) {
            size_t vlen = cios_strlen(hosted_index[i].version);
            if (vlen == cios_strlen(req_version) && cios_memcmp(hosted_index[i].version, req_version, vlen) == 0) {
                *out_hash = hosted_index[i].hash;
                return 0;
            }
        }
    }
    return -2;
}

int test_seal_pkg_resolver(void) {
    const char *resolved_hash = 0;

    /* Valid resolution */
    if (seal_resolve_hosted_pkg("seal-core", "0.1.0", &resolved_hash) != 0) {
        return 1;
    }
    if (!resolved_hash || cios_memcmp(resolved_hash, "sha256:4a5b6c", 13) != 0) {
        return 2;
    }

    /* Version mismatch */
    if (seal_resolve_hosted_pkg("seal-core", "0.9.9", &resolved_hash) != -2) {
        return 3;
    }

    /* Package unknown */
    if (seal_resolve_hosted_pkg("nonexistent", "0.1.0", &resolved_hash) != -2) {
        return 4;
    }

    /* Invalid params */
    if (seal_resolve_hosted_pkg(0, "0.1.0", &resolved_hash) != -1) {
        return 5;
    }

    return 0;
}

int main(void) {
    return test_seal_pkg_resolver();
}
