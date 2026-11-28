#include "include/vfs.h"
#include "include/proc.h"
#include <stdint.h>

#define VFS_MAX_FILES 48
#define VFS_NAME 64
#define VFS_MAX_SIZE 131072

struct vfs_file {
    char name[VFS_NAME]; /* absolute path without leading '/' */
    uint8_t *data;
    uint32_t size;
    int used;
    int is_dir;
    uint32_t mode; /* M8 #200: permission bits, e.g. 0644 */
    int uid;       /* owner uid */
    int gid;       /* owner gid */
};

/* M8 #200: Unix-style permission check on a vnode's mode/owner.
   Root (euid 0) always passes. Otherwise owner bits apply when the
   caller's euid matches, group bits when the egid matches, else the
   other bits. */
static int perm_ok(uint32_t mode, int uid, int gid, int perm) {
    if (proc_geteuid() == 0) return 1;
    int bits;
    if (proc_geteuid() == uid) bits = (int)((mode >> 6) & 7);
    else if (proc_getegid() == gid) bits = (int)((mode >> 3) & 7);
    else bits = (int)(mode & 7);
    return (bits & perm) == perm;
}

/* Parent directory of an absolute (no leading '/') path into parent.
   "" means the filesystem root, which is 0755 root-owned. */
static void parent_of(const char *abs, char *parent) {
    int last = -1;
    for (int i = 0; abs[i]; i++)
        if (abs[i] == '/') last = i;
    if (last < 0) { parent[0] = 0; return; }
    int i = 0;
    while (i < last && i < VFS_NAME - 1) { parent[i] = abs[i]; i++; }
    parent[i] = 0;
}

/* Write permission on the parent directory, when it exists as an entry.
   A missing parent (e.g. top-level create, or a path whose intermediate
   dirs were never created) imposes no check. */
static int find_exact(const char *abs);
static int parent_perm_ok(const char *abs, int perm);


static struct vfs_file files[VFS_MAX_FILES];
static uint8_t storage[VFS_MAX_FILES][VFS_MAX_SIZE];
static char cwd[VFS_NAME] = ""; /* "" = root */

static int streq(const char *a, const char *b) {
    while (*a && *b && *a == *b) { a++; b++; }
    return *a == 0 && *b == 0;
}

int vfs_resolve_at(const char *base, const char *path, char *dst, int max) {
    if (!path || !dst || max < 2) return -1;
    char tmp[VFS_NAME * 2];
    int ti = 0;
    if (path[0] == '/') {
        /* absolute */
        int i = 0;
        while (path[i] == '/') i++;
        while (path[i] && ti < (int)sizeof(tmp) - 1)
            tmp[ti++] = path[i++];
    } else if (base) {
        /* relative to base */
        int i = 0;
        while (base[i] && ti < (int)sizeof(tmp) - 1)
            tmp[ti++] = base[i++];
        if (ti && path[0] && ti < (int)sizeof(tmp) - 1)
            tmp[ti++] = '/';
        i = 0;
        while (path[i] && ti < (int)sizeof(tmp) - 1)
            tmp[ti++] = path[i++];
    }
    tmp[ti] = 0;

    /* Collapse . and .. */
    char parts[16][VFS_NAME];
    int np = 0;
    int i = 0;
    while (tmp[i]) {
        while (tmp[i] == '/') i++;
        if (!tmp[i]) break;
        char seg[VFS_NAME];
        int si = 0;
        while (tmp[i] && tmp[i] != '/' && si < VFS_NAME - 1)
            seg[si++] = tmp[i++];
        seg[si] = 0;
        if (seg[0] == '.' && seg[1] == 0)
            continue;
        if (seg[0] == '.' && seg[1] == '.' && seg[2] == 0) {
            if (np > 0) np--;
            continue;
        }
        if (np < 16) {
            int k = 0;
            while (seg[k] && k < VFS_NAME - 1) {
                parts[np][k] = seg[k];
                k++;
            }
            parts[np][k] = 0;
            np++;
        }
    }
    int di = 0;
    for (int p = 0; p < np; p++) {
        if (di && di < max - 1) dst[di++] = '/';
        for (int k = 0; parts[p][k] && di < max - 1; k++)
            dst[di++] = parts[p][k];
    }
    dst[di] = 0;
    return 0;
}

/* Phase AR: normalize path (handles ., .., multi-segment relative). No leading slash. */
int vfs_resolve(const char *path, char *dst, int max) {
    return vfs_resolve_at(cwd, path, dst, max);
}

const char *vfs_getcwd(void) {
    return cwd[0] ? cwd : "/";
}

static int parent_perm_ok(const char *abs, int perm) {
    char parent[VFS_NAME];
    parent_of(abs, parent);
    if (!parent[0]) return perm_ok(VFS_MODE_DIR, 0, 0, perm);
    int idx = find_exact(parent);
    if (idx < 0) return 1; /* no parent entry: nothing to check */
    return perm_ok(files[idx].mode, files[idx].uid, files[idx].gid, perm);
}

static int find_exact(const char *abs) {
    for (int i = 0; i < VFS_MAX_FILES; i++) {
        if (!files[i].used) continue;
        if (streq(files[i].name, abs)) return i;
    }
    return -1;
}

static void vfs_set_ex(const char *name, const char *content, int is_dir) {
    int slot = find_exact(name);
    if (slot < 0) {
        for (int i = 0; i < VFS_MAX_FILES; i++)
            if (!files[i].used) { slot = i; break; }
    }
    if (slot < 0) return;
    int n = 0;
    while (name[n] && n < VFS_NAME - 1) {
        files[slot].name[n] = name[n];
        n++;
    }
    files[slot].name[n] = 0;
    n = 0;
    if (content) {
        while (content[n] && n < VFS_MAX_SIZE - 1) {
            storage[slot][n] = (uint8_t)content[n];
            n++;
        }
    }
    storage[slot][n] = 0;
    files[slot].data = storage[slot];
    files[slot].size = (uint32_t)n;
    if (!files[slot].used) {
        /* New file: fresh mode/owner; overwrite keeps the old ones. */
        files[slot].mode = is_dir ? VFS_MODE_DIR : VFS_MODE_FILE;
        files[slot].uid = proc_geteuid();
        files[slot].gid = proc_getegid();
    }
    files[slot].used = 1;
    files[slot].is_dir = is_dir;
}

static void vfs_set(const char *name, const char *content) {
    vfs_set_ex(name, content, 0);
}

void vfs_init(void) {
    for (int i = 0; i < VFS_MAX_FILES; i++) {
        files[i].used = 0;
        files[i].is_dir = 0;
        files[i].mode = 0;
        files[i].uid = 0;
        files[i].gid = 0;
    }
    cwd[0] = 0;
    vfs_set("hello.txt", "Hello from CIOS ramfs!\n");
    vfs_set("readme.txt",
            "CIOS hierarchical ramfs (N3)\n"
            "Commands: ls cd pwd mkdir cat\n");
    vfs_set("version", "CIOS 0.99.0\n");
    vfs_set("motd", "Welcome to CIOS — hierarchical VFS\n");
    vfs_set("uname", "CIOS 0.99.0 multi-arch\n");
    vfs_set_ex("bin", "(dir)\n", 1);
    vfs_set_ex("home", "(dir)\n", 1);
    {
        extern const uint8_t user_hello_elf[];
        extern const uint32_t user_hello_elf_len;
        vfs_put_blob("bin/hello", user_hello_elf, user_hello_elf_len);
    }
    {
        extern const uint8_t evolve_demo_pkg[];
        extern const uint32_t evolve_demo_pkg_len;
        extern const uint8_t demo_install_pkg[];
        extern const uint32_t demo_install_pkg_len;
        vfs_put_blob("update.pkg", evolve_demo_pkg, evolve_demo_pkg_len);
        vfs_put_blob("demo_install.pkg", demo_install_pkg, demo_install_pkg_len);
    }
    {
        extern const uint8_t user_guihello_elf[];
        extern const uint32_t user_guihello_elf_len;
        vfs_put_blob("bin/guihello", user_guihello_elf, user_guihello_elf_len);
        extern const uint8_t user_nc_elf[];
        extern const uint32_t user_nc_elf_len;
        vfs_put_blob("bin/nc", user_nc_elf, user_nc_elf_len);
        extern const uint8_t user_echod_elf[];
        extern const uint32_t user_echod_elf_len;
        vfs_put_blob("bin/echod", user_echod_elf, user_echod_elf_len);
        extern const uint8_t user_httpserv_elf[];
        extern const uint32_t user_httpserv_elf_len;
        vfs_put_blob("bin/httpserv", user_httpserv_elf, user_httpserv_elf_len);
        extern const uint8_t user_filewatch_elf[];
        extern const uint32_t user_filewatch_elf_len;
        vfs_put_blob("bin/filewatch", user_filewatch_elf, user_filewatch_elf_len);
        extern const uint8_t user_ls_elf[];
        extern const uint32_t user_ls_elf_len;
        vfs_put_blob("bin/ls", user_ls_elf, user_ls_elf_len);
        extern const uint8_t user_cd_elf[];
        extern const uint32_t user_cd_elf_len;
        vfs_put_blob("bin/cd", user_cd_elf, user_cd_elf_len);
        extern const uint8_t user_mkdir_elf[];
        extern const uint32_t user_mkdir_elf_len;
        vfs_put_blob("bin/mkdir", user_mkdir_elf, user_mkdir_elf_len);
        extern const uint8_t user_cat_elf[];
        extern const uint32_t user_cat_elf_len;
        vfs_put_blob("bin/cat", user_cat_elf, user_cat_elf_len);
        extern const uint8_t user_rm_elf[];
        extern const uint32_t user_rm_elf_len;
        vfs_put_blob("bin/rm", user_rm_elf, user_rm_elf_len);
        extern const uint8_t user_touch_elf[];
        extern const uint32_t user_touch_elf_len;
        vfs_put_blob("bin/touch", user_touch_elf, user_touch_elf_len);
        extern const uint8_t user_cp_elf[];
        extern const uint32_t user_cp_elf_len;
        vfs_put_blob("bin/cp", user_cp_elf, user_cp_elf_len);
        extern const uint8_t user_mv_elf[];
        extern const uint32_t user_mv_elf_len;
        vfs_put_blob("bin/mv", user_mv_elf, user_mv_elf_len);
        extern const uint8_t user_echo_elf[];
        extern const uint32_t user_echo_elf_len;
        vfs_put_blob("bin/echo", user_echo_elf, user_echo_elf_len);
        extern const uint8_t user_grep_elf[];
        extern const uint32_t user_grep_elf_len;
        vfs_put_blob("bin/grep", user_grep_elf, user_grep_elf_len);
        extern const uint8_t user_wc_elf[];
        extern const uint32_t user_wc_elf_len;
        vfs_put_blob("bin/wc", user_wc_elf, user_wc_elf_len);
        extern const uint8_t user_head_elf[];
        extern const uint32_t user_head_elf_len;
        vfs_put_blob("bin/head", user_head_elf, user_head_elf_len);
        extern const uint8_t user_tail_elf[];
        extern const uint32_t user_tail_elf_len;
        vfs_put_blob("bin/tail", user_tail_elf, user_tail_elf_len);
        extern const uint8_t user_sort_elf[];
        extern const uint32_t user_sort_elf_len;
        vfs_put_blob("bin/sort", user_sort_elf, user_sort_elf_len);
        extern const uint8_t user_uniq_elf[];
        extern const uint32_t user_uniq_elf_len;
        vfs_put_blob("bin/uniq", user_uniq_elf, user_uniq_elf_len);
    }
    {
        extern const uint8_t user_compositor_elf[];
        extern const uint32_t user_compositor_elf_len;
        extern const uint8_t user_uterm_elf[];
        extern const uint32_t user_uterm_elf_len;
        extern const uint8_t user_files_elf[];
        extern const uint32_t user_files_elf_len;
        extern const uint8_t user_init_elf[];
        extern const uint32_t user_init_elf_len;
        vfs_put_blob("bin/compositor", user_compositor_elf, user_compositor_elf_len);
        vfs_put_blob("bin/uterm", user_uterm_elf, user_uterm_elf_len);
        vfs_put_blob("bin/files", user_files_elf, user_files_elf_len);
        vfs_put_blob("bin/init", user_init_elf, user_init_elf_len);
    }
}

/* List only entries directly under cwd (one path segment) */
int vfs_list_cwd(char *out, int max) {
    int pos = 0;
    int cwd_len = 0;
    while (cwd[cwd_len]) cwd_len++;
    for (int i = 0; i < VFS_MAX_FILES; i++) {
        if (!files[i].used) continue;
        const char *n = files[i].name;
        /* must be under cwd */
        int j = 0;
        if (cwd_len) {
            while (j < cwd_len && n[j] == cwd[j]) j++;
            if (j != cwd_len) continue;
            if (n[j] != '/') continue;
            j++; /* skip slash */
        }
        /* single segment only */
        int k = j;
        while (n[k] && n[k] != '/') k++;
        if (n[k] == '/') continue; /* deeper — skip */
        int seglen = k - j;
        if (seglen <= 0) continue;
        if (pos + seglen + 3 >= max) break;
        for (int s = 0; s < seglen; s++)
            out[pos++] = n[j + s];
        if (files[i].is_dir)
            out[pos++] = '/';
        out[pos++] = '\n';
    }
    out[pos] = 0;
    return pos;
}

int vfs_list(char *out, int max) {
    return vfs_list_cwd(out, max);
}

static int open_resolved(const char *path, char *abs, int absmax) {
    if (vfs_resolve(path, abs, absmax) < 0) return -1;
    return find_exact(abs);
}

int vfs_read(const char *path, char *buf, int max) {
    char abs[VFS_NAME];
    int idx = open_resolved(path, abs, VFS_NAME);
    if (idx < 0) return -1;
    if (files[idx].is_dir) return -1;
    if (!perm_ok(files[idx].mode, files[idx].uid, files[idx].gid, VFS_PERM_R)) return -1;
    uint32_t n = files[idx].size;
    if ((int)n > max - 1) n = (uint32_t)(max - 1);
    for (uint32_t i = 0; i < n; i++)
        buf[i] = (char)files[idx].data[i];
    buf[n] = 0;
    return (int)n;
}

int vfs_read_raw(const char *path, uint8_t *buf, int max) {
    char abs[VFS_NAME];
    int idx = open_resolved(path, abs, VFS_NAME);
    if (idx < 0) return -1;
    if (files[idx].is_dir) return -1;
    if (!perm_ok(files[idx].mode, files[idx].uid, files[idx].gid, VFS_PERM_R)) return -1;
    uint32_t n = files[idx].size;
    if ((int)n > max) n = (uint32_t)max;
    for (uint32_t i = 0; i < n; i++)
        buf[i] = files[idx].data[i];
    return (int)n;
}

int vfs_is_dir(const char *path) {
    char abs[VFS_NAME];
    int idx = open_resolved(path, abs, VFS_NAME);
    if (idx < 0) return 0;
    return files[idx].is_dir;
}

int vfs_write(const char *path, const char *data, int len) {
    char abs[VFS_NAME];
    if (vfs_resolve(path, abs, VFS_NAME) < 0) return -1;
    {
        int idx = find_exact(abs);
        if (idx >= 0) {
            if (!perm_ok(files[idx].mode, files[idx].uid, files[idx].gid, VFS_PERM_W)) return -1;
        } else if (!parent_perm_ok(abs, VFS_PERM_W)) return -1;
    }
    /* directory marker convention: ends with /. */
    int is_dir = 0;
    int al = 0;
    while (abs[al]) al++;
    if (al >= 2 && abs[al - 2] == '/' && abs[al - 1] == '.') {
        abs[al - 2] = 0; /* store as dir name without /. */
        is_dir = 1;
    }
    char tmp[VFS_MAX_SIZE];
    if (len < 0) {
        int i = 0;
        while (data[i] && i < VFS_MAX_SIZE - 1) {
            tmp[i] = data[i];
            i++;
        }
        tmp[i] = 0;
    } else {
        if (len > VFS_MAX_SIZE - 1) len = VFS_MAX_SIZE - 1;
        for (int i = 0; i < len; i++) tmp[i] = data[i];
        tmp[len] = 0;
    }
    vfs_set_ex(abs, tmp, is_dir);
    return 0;
}

int vfs_put_blob(const char *path, const uint8_t *data, uint32_t len) {
    if (!path || !data) return -1;
    char abs[VFS_NAME];
    if (vfs_resolve(path, abs, VFS_NAME) < 0) return -1;
    int slot = find_exact(abs);
    if (slot < 0) {
        for (int i = 0; i < VFS_MAX_FILES; i++)
            if (!files[i].used) { slot = i; break; }
    }
    if (slot < 0) return -1;
    int n = 0;
    while (abs[n] && n < VFS_NAME - 1) {
        files[slot].name[n] = abs[n];
        n++;
    }
    files[slot].name[n] = 0;
    if (len > VFS_MAX_SIZE) len = VFS_MAX_SIZE;
    for (uint32_t i = 0; i < len; i++)
        storage[slot][i] = data[i];
    files[slot].data = storage[slot];
    files[slot].size = len;
    if (!files[slot].used) {
        files[slot].mode = VFS_MODE_FILE;
        files[slot].uid = proc_geteuid();
        files[slot].gid = proc_getegid();
    }
    files[slot].used = 1;
    files[slot].is_dir = 0;
    return 0;
}

int vfs_mkdir(const char *path) {
    char abs[VFS_NAME];
    if (vfs_resolve(path, abs, VFS_NAME) < 0) return -1;
    if (!abs[0]) return -1;
    if (!parent_perm_ok(abs, VFS_PERM_W)) return -1;
    if (find_exact(abs) >= 0) {
        int idx = find_exact(abs);
        if (files[idx].is_dir) return 0;
        return -1; /* exists as file */
    }
    vfs_set_ex(abs, "(dir)\n", 1);
    return 0;
}

int vfs_chdir(const char *path) {
    char abs[VFS_NAME];
    if (!path || !path[0]) {
        cwd[0] = 0;
        return 0;
    }
    if (vfs_resolve(path, abs, VFS_NAME) < 0) return -1;
    if (!abs[0]) {
        cwd[0] = 0;
        return 0;
    }
    int idx = find_exact(abs);
    if (idx < 0 || !files[idx].is_dir)
        return -1;
    if (!perm_ok(files[idx].mode, files[idx].uid, files[idx].gid, VFS_PERM_X))
        return -1;
    int i = 0;
    while (abs[i] && i < VFS_NAME - 1) {
        cwd[i] = abs[i];
        i++;
    }
    cwd[i] = 0;
    return 0;
}


/* Phase AT: remove a file or empty directory */
int vfs_unlink(const char *path) {
    char abs[VFS_NAME];
    if (vfs_resolve(path, abs, VFS_NAME) < 0) return -1;
    int idx = find_exact(abs);
    if (idx < 0) return -1;
    if (!parent_perm_ok(abs, VFS_PERM_W)) return -1;
    files[idx].used = 0;
    files[idx].size = 0;
    files[idx].name[0] = 0;
    return 0;
}

/* M8 #200: public vnode accessors. */
int vfs_permission(const char *path, int perm) {
    char abs[VFS_NAME];
    if (vfs_resolve(path, abs, VFS_NAME) < 0) return -2;
    int idx = find_exact(abs);
    if (idx < 0) return -2;
    return perm_ok(files[idx].mode, files[idx].uid, files[idx].gid, perm) ? 0 : -1;
}

int vfs_get_vnode(const char *path, struct vnode *out) {
    char abs[VFS_NAME];
    if (!out) return -1;
    if (vfs_resolve(path, abs, VFS_NAME) < 0) return -1;
    int idx = find_exact(abs);
    if (idx < 0) return -1;
    out->mode = files[idx].mode;
    out->uid = files[idx].uid;
    out->gid = files[idx].gid;
    return 0;
}

int vfs_set_mode(const char *path, uint32_t mode) {
    char abs[VFS_NAME];
    if (!proc_has_cap(CAP_ADMIN)) return -1;
    if (vfs_resolve(path, abs, VFS_NAME) < 0) return -1;
    int idx = find_exact(abs);
    if (idx < 0) return -1;
    files[idx].mode = mode & 0777;
    return 0;
}

int vfs_chown(const char *path, int uid, int gid) {
    char abs[VFS_NAME];
    if (!proc_has_cap(CAP_ADMIN)) return -1;
    if (vfs_resolve(path, abs, VFS_NAME) < 0) return -1;
    int idx = find_exact(abs);
    if (idx < 0) return -1;
    files[idx].uid = uid;
    files[idx].gid = gid;
    return 0;
}
