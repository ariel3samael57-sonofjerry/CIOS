/* Freestanding SEAL package manager skeleton tests (CIOS freestanding C11) */

typedef unsigned long size_t;

struct seal_pkg_manifest {
    const char *name;
    const char *version;
    unsigned int dep_count;
};

static int cios_strcmp(const char *s1, const char *s2)
{
    while (*s1 && (*s1 == *s2)) {
        s1++;
        s2++;
    }
    return *(const unsigned char *)s1 - *(const unsigned char *)s2;
}

static int seal_pkg_validate_manifest(const struct seal_pkg_manifest *pkg)
{
    if (!pkg || !pkg->name || !pkg->version) {
        return -1;
    }
    if (pkg->name[0] == '\0' || pkg->version[0] == '\0') {
        return -2;
    }
    if (pkg->dep_count > 64) {
        return -3;
    }
    return 0;
}

int main(void)
{
    struct seal_pkg_manifest valid_pkg = {
        .name = "seal-core",
        .version = "0.1.0",
        .dep_count = 2
    };
    struct seal_pkg_manifest invalid_pkg = {
        .name = "",
        .version = "0.1.0",
        .dep_count = 0
    };

    if (seal_pkg_validate_manifest(&valid_pkg) != 0) return 1;
    if (seal_pkg_validate_manifest(&invalid_pkg) == 0) return 2;
    if (seal_pkg_validate_manifest((const struct seal_pkg_manifest *)0) == 0) return 3;

    return 0;
}
