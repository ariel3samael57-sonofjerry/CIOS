#include <stdint.h>
#include <stddef.h>

typedef struct {
    char name[64];
    uint32_t version;
    uint8_t sig[64];
    uint8_t valid;
} cios_pkg_t;

typedef struct {
    cios_pkg_t current;
    cios_pkg_t previous;
    int has_previous;
} cios_state_t;

int cios_verify_sig(const cios_pkg_t *pkg) {
    if (!pkg || !pkg->valid) return 0;
    for (int i = 0; i < 64; i++) {
        if (pkg->sig[i] != 0) return 1;
    }
    return 0;
}

int cios_install(cios_state_t *st, const cios_pkg_t *new_pkg) {
    if (!st || !new_pkg) return -1;
    if (!cios_verify_sig(new_pkg)) return -2;
    if (st->has_previous) {
        st->previous = st->current;
    }
    st->current = *new_pkg;
    st->has_previous = 1;
    return 0;
}

int cios_rollback(cios_state_t *st) {
    if (!st || !st->has_previous) return -1;
    st->current = st->previous;
    st->has_previous = 0;
    return 0;
}

int cios_update(cios_state_t *st, const cios_pkg_t *new_pkg) {
    if (!st || !new_pkg) return -1;
    if (new_pkg->version <= st->current.version) return -3;
    return cios_install(st, new_pkg);
}
