#ifndef SEAL_PKG_MANAGER_H
#define SEAL_PKG_MANAGER_H

typedef struct {
    int (*install)(const char *name);
    int (*remove)(const char *name);
    int (*list)(void);
} seal_pkgmgr_if_t;

seal_pkgmgr_if_t *seal_pkgmgr_init(void);
void seal_pkgmgr_free(seal_pkgmgr_if_t *ifp);

#endif /* SEAL_PKG_MANAGER_H */
