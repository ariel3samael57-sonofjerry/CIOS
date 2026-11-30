#include "include/vfs.h"
#include "include/proc.h"
#include <stdint.h>
#include <stddef.h>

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

/* #131: mount table + ramfs vnode pool. The ops table itself is defined
   with the mount code below (after vfs_init); these declarations let
   vfs_init set the table and root up before any lookup runs. */
#define VFS_MAX_MOUNTS 8

struct vfs_mount {
    char path[VFS_NAME]; /* normalized mount point, no leading / */
    struct vnode *root;
    int used;
};

static struct vfs_mount mounts[VFS_MAX_MOUNTS];
static struct vnode ramfs_vnodes[VFS_MAX_FILES];
static struct vnode ramfs_root;

static const struct vnode_ops ramfs_vnode_ops;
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

/* len<0: content is NUL-terminated (old behaviour). len>=0: copy
 * exactly len bytes. Either way the copy goes straight from the
 * source into the file's static storage -- there is deliberately
 * no intermediate buffer: the old vfs_write kept a 128 KiB stack
 * array (VFS_MAX_SIZE) that overflowed the 16 KiB kernel stack. */
static void vfs_set_ex(const char *name, const char *content, int len, int is_dir) {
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
        if (len < 0) {
            while (content[n] && n < VFS_MAX_SIZE - 1) {
                storage[slot][n] = (uint8_t)content[n];
                n++;
            }
        } else {
            if (len > VFS_MAX_SIZE - 1) len = VFS_MAX_SIZE - 1;
            for (n = 0; n < len; n++)
                storage[slot][n] = (uint8_t)content[n];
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
    vfs_set_ex(name, content, -1, 0);
}

void vfs_init(void) {
    int m;
    for (int i = 0; i < VFS_MAX_FILES; i++) {
        files[i].used = 0;
        files[i].is_dir = 0;
        files[i].mode = 0;
        files[i].uid = 0;
        files[i].gid = 0;
    }
    for (m = 0; m < VFS_MAX_MOUNTS; m++) {
        mounts[m].used = 0;
        mounts[m].root = 0;
        mounts[m].path[0] = 0;
    }
    ramfs_root.ops = &ramfs_vnode_ops;
    ramfs_root.data = 0;
    ramfs_root.refcount = 0;
    ramfs_root.mode = VFS_MODE_DIR;
    ramfs_root.uid = 0;
    ramfs_root.gid = 0;
    ramfs_root.flags = VN_DIR;
    cwd[0] = 0;
    vfs_set("hello.txt", "Hello from CIOS ramfs!\n");
    vfs_set("readme.txt",
            "CIOS hierarchical ramfs (N3)\n"
            "Commands: ls cd pwd mkdir cat\n");
    vfs_set("version", "CIOS 0.99.0\n");
    vfs_set("motd", "Welcome to CIOS — hierarchical VFS\n");
    vfs_set("uname", "CIOS 0.99.0 multi-arch\n");
    vfs_set_ex("bin", "(dir)\n", -1, 1);
    vfs_set_ex("home", "(dir)\n", -1, 1);
    vfs_set_ex("apps", "(dir)\n", -1, 1);
    vfs_set_ex("shell", "(dir)\n", -1, 1);
    /* Phase 1: app registry. Keep in sync with apps/manifest. */
    vfs_set("apps/manifest",
            "# CIOS app registry (phase 1)\n"
            "# Format: name|path|category|icon|width|height|shm\n"
            "#   name     - display name (also the window title)\n"
            "#   path     - VFS path of the binary (bin/...)\n"
            "#   category - group shown in the launcher grid\n"
            "#   icon     - one glyph drawn in the launcher grid\n"
            "#   width x height - window content size in pixels (w*h*4 <= 4096:\n"
            "#                    one SHM region holds at most 1024 pixels)\n"
            "#   shm      - SHM region name the app draws into (\"-\" = fullscreen app,\n"
            "#              not windowed yet; the launcher will not launch it as a window)\n"
            "# Only Hello is windowed in phase 1. Terminal/Files draw directly to the\n"
            "# framebuffer and cannot run under the compositor yet (phase 4). The other\n"
            "# entries are registered for the grid; their binaries land in later phases.\n"
            "# This file is the source of truth; the same content is registered in the\n"
            "# VFS by kernel/vfs.c (vfs_set \"apps/manifest\") at boot. Keep them in sync.\n"
            "Hello|bin/guihello|Apps|H|64|16|win0\n"
            "Terminal|bin/uterm|System|T|64|16|-\n"
            "Files|bin/files|System|F|64|16|-\n"
            "Calculator|bin/calc|Tools|C|64|16|win-calc\n"
            "Clock|bin/clock|System|K|64|16|win-clock\n"
            "System|bin/sysmon|System|S|64|16|win-sys\n"
            "Network|bin/netstat|Network|N|64|16|win-net\n"
            "Control|bin/settings|System|G|64|16|win-ctl\n"
            "Welcome|bin/welcome|System|W|64|16|win-wel\n"
            "Editor|bin/editor|Tools|E|64|16|win-edit\n"
            "\n");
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
        extern const uint8_t user_launcher_elf[];
        extern const uint32_t user_launcher_elf_len;
        extern const uint8_t user_uterm_elf[];
        extern const uint32_t user_uterm_elf_len;
        extern const uint8_t user_files_elf[];
        extern const uint32_t user_files_elf_len;
        extern const uint8_t user_init_elf[];
        extern const uint32_t user_init_elf_len;
        vfs_put_blob("bin/compositor", user_compositor_elf, user_compositor_elf_len);
        vfs_put_blob("bin/launcher", user_launcher_elf, user_launcher_elf_len);
        vfs_put_blob("bin/uterm", user_uterm_elf, user_uterm_elf_len);
        vfs_put_blob("bin/files", user_files_elf, user_files_elf_len);
        vfs_put_blob("bin/init", user_init_elf, user_init_elf_len);
    }
}

/* ---- #131: mount table + vnode walk ---- */

/* Slot index for a ramfs vnode, or -1 for the root. (Slot 0 also has
   data == 0, so the root is told apart by pointer identity.) */
static int ramfs_slot_of(struct vnode *vn) {
    if (!vn || vn == &ramfs_root)
        return -1;
    return (int)(uintptr_t)vn->data;
}

/* Join dir's path with a single component into dst. */
static int ramfs_join(struct vnode *dir, const char *name, char *dst, int max) {
    int di = 0;
    int ni = 0;
    int dslot;
    if (!dir || !name || !dst || max < 2)
        return -1;
    if (dir != &ramfs_root) {
        dslot = ramfs_slot_of(dir);
        if (dslot < 0 || !files[dslot].used || !files[dslot].is_dir)
            return -1;
        while (files[dslot].name[di] && di < max - 1) {
            dst[di] = files[dslot].name[di];
            di++;
        }
        if (di < max - 1)
            dst[di++] = '/';
    }
    while (name[ni] && di < max - 1) {
        dst[di] = name[ni];
        ni++;
    }
    dst[di] = 0;
    return 0;
}

static int ramfs_lookup(struct vnode *dir, const char *name, struct vnode **out) {
    char cand[VFS_NAME];
    struct vnode *vn;
    int slot;
    if (!dir || !name || !out || !name[0])
        return -1;
    if (ramfs_join(dir, name, cand, VFS_NAME) < 0)
        return -1;
    slot = find_exact(cand);
    if (slot < 0)
        return -1;
    vn = &ramfs_vnodes[slot];
    vn->ops = &ramfs_vnode_ops;
    vn->data = (void *)(uintptr_t)slot;
    vn->refcount = 0;
    vn->mode = files[slot].mode;
    vn->uid = files[slot].uid;
    vn->gid = files[slot].gid;
    vn->flags = files[slot].is_dir ? VN_DIR : 0;
    *out = vn;
    return 0;
}

static int ramfs_read(struct vnode *vn, uint8_t *buf, uint32_t len, uint32_t off) {
    int slot = ramfs_slot_of(vn);
    uint32_t avail;
    uint32_t n;
    uint32_t i;
    if (slot < 0 || !buf)
        return -1;
    if (!files[slot].used || files[slot].is_dir)
        return -1;
    if (off >= files[slot].size)
        return 0;
    avail = files[slot].size - off;
    n = len < avail ? len : avail;
    for (i = 0; i < n; i++)
        buf[i] = files[slot].data[off + i];
    return (int)n;
}

static int ramfs_write(struct vnode *vn, const uint8_t *buf, uint32_t len, uint32_t off) {
    int slot = ramfs_slot_of(vn);
    uint32_t n;
    uint32_t i;
    if (slot < 0 || !buf)
        return -1;
    if (!files[slot].used || files[slot].is_dir)
        return -1;
    if (off != 0)
        return -1; /* replace-only: no append yet */
    n = len > VFS_MAX_SIZE ? VFS_MAX_SIZE : len;
    for (i = 0; i < n; i++)
        storage[slot][i] = buf[i];
    files[slot].size = n;
    return (int)n;
}

static int ramfs_readdir(struct vnode *dir, char *out, uint32_t max) {
    int slot = ramfs_slot_of(dir);
    const char *prefix;
    int plen = 0;
    uint32_t pos = 0;
    int i;
    if (!dir || !out || max == 0)
        return -1;
    if (dir == &ramfs_root) {
        prefix = "";
    } else {
        if (slot < 0 || !files[slot].used || !files[slot].is_dir)
            return -1;
        prefix = files[slot].name;
    }
    while (prefix[plen])
        plen++;
    for (i = 0; i < VFS_MAX_FILES; i++) {
        const char *n;
        int j = 0;
        int k;
        int seglen;
        int s;
        if (!files[i].used)
            continue;
        n = files[i].name;
        if (plen) {
            while (j < plen && n[j] == prefix[j])
                j++;
            if (j != plen)
                continue;
            if (n[j] != '/')
                continue;
            j++;
        }
        k = j;
        while (n[k] && n[k] != '/')
            k++;
        if (n[k] == '/')
            continue; /* deeper — skip */
        seglen = k - j;
        if (seglen <= 0)
            continue;
        if (pos + (uint32_t)seglen + 3 >= max)
            break;
        for (s = 0; s < seglen; s++)
            out[pos++] = n[j + s];
        if (files[i].is_dir)
            out[pos++] = '/';
        out[pos++] = '\n';
    }
    out[pos] = 0;
    return (int)pos;
}

static int ramfs_mkdir(struct vnode *dir, const char *name) {
    char cand[VFS_NAME];
    int slot;
    if (ramfs_join(dir, name, cand, VFS_NAME) < 0)
        return -1;
    slot = find_exact(cand);
    if (slot >= 0)
        return files[slot].is_dir ? 0 : -1;
    vfs_set_ex(cand, "(dir)\n", -1, 1);
    return 0;
}

static int ramfs_create(struct vnode *dir, const char *name) {
    char cand[VFS_NAME];
    if (ramfs_join(dir, name, cand, VFS_NAME) < 0)
        return -1;
    if (find_exact(cand) >= 0)
        return 0; /* already exists */
    vfs_set_ex(cand, "", -1, 0);
    return 0;
}

static int ramfs_unlink(struct vnode *dir, const char *name) {
    char cand[VFS_NAME];
    int slot;
    if (ramfs_join(dir, name, cand, VFS_NAME) < 0)
        return -1;
    slot = find_exact(cand);
    if (slot < 0)
        return -1;
    files[slot].used = 0;
    files[slot].size = 0;
    files[slot].name[0] = 0;
    return 0;
}

static const struct vnode_ops ramfs_vnode_ops = {
    ramfs_lookup, ramfs_read, ramfs_write, ramfs_readdir,
    ramfs_mkdir, ramfs_create, ramfs_unlink
};

/* Mount whose point is exactly `abs` (normalized, no leading '/'), or -1. */
static int vfs_mount_find(const char *abs) {
    int m;
    for (m = 0; m < VFS_MAX_MOUNTS; m++) {
        if (mounts[m].used && streq(mounts[m].path, abs))
            return m;
    }
    return -1;
}

/* Longest mount that `abs` sits under: returns the mount index, or -1.
   *rel_out (if given) is the path inside the mount ("" for the point). */
static int vfs_under_mount(const char *abs, const char **rel_out) {
    int best = -1;
    int bestlen = -1;
    int m;
    for (m = 0; m < VFS_MAX_MOUNTS; m++) {
        int ml = 0;
        int i;
        if (!mounts[m].used)
            continue;
        while (mounts[m].path[ml])
            ml++;
        if (ml <= bestlen)
            continue;
        i = 0;
        while (i < ml && abs[i] == mounts[m].path[i])
            i++;
        if (i != ml)
            continue;
        if (abs[ml] != 0 && abs[ml] != '/')
            continue;
        best = m;
        bestlen = ml;
    }
    if (best < 0)
        return -1;
    if (rel_out) {
        const char *r = abs + bestlen;
        if (*r == '/')
            r++;
        *rel_out = r;
    }
    return best;
}

/* Walk an already-normalized absolute path (no leading '/', "" = root),
   crossing mounts. Returns the vnode (borrowed) or NULL. */
static struct vnode *vfs_lookup_abs(const char *abs) {
    char prefix[VFS_NAME];
    char comp[VFS_NAME];
    struct vnode *cur;
    int pi = 0;
    int i = 0;
    if (!abs)
        return NULL;
    if (!abs[0])
        return &ramfs_root;
    cur = &ramfs_root;
    prefix[0] = 0;
    while (abs[i]) {
        int ci = 0;
        int k = 0;
        int mi;
        struct vnode *next = NULL;
        while (abs[i] && abs[i] != '/' && ci < VFS_NAME - 1)
            comp[ci++] = abs[i++];
        comp[ci] = 0;
        if (abs[i] == '/')
            i++;
        if (!comp[0])
            continue;
        if (pi && pi < VFS_NAME - 1)
            prefix[pi++] = '/';
        while (comp[k] && pi < VFS_NAME - 1)
            prefix[pi++] = comp[k++];
        prefix[pi] = 0;
        mi = vfs_mount_find(prefix);
        if (mi >= 0) {
            cur = mounts[mi].root;
            continue;
        }
        if (!cur->ops || !cur->ops->lookup)
            return NULL;
        if (cur->ops->lookup(cur, comp, &next) < 0 || !next)
            return NULL;
        cur = next;
    }
    return cur;
}

struct vnode *vfs_lookup(const char *path) {
    char abs[VFS_NAME];
    if (!path)
        return NULL;
    if (vfs_resolve(path, abs, VFS_NAME) < 0)
        return NULL;
    return vfs_lookup_abs(abs);
}

/* 1 if `path` is under a mount (*vn_out = vnode, or NULL when the file
   does not exist under the mount); 0 when served by ramfs. */
static int vfs_mounted_lookup(const char *path, struct vnode **vn_out) {
    char abs[VFS_NAME];
    const char *rel = NULL;
    if (!path || !vn_out)
        return 0;
    if (vfs_resolve(path, abs, VFS_NAME) < 0)
        return 0;
    if (vfs_under_mount(abs, &rel) < 0)
        return 0;
    *vn_out = vfs_lookup_abs(abs);
    return 1;
}

/* Split normalized `abs` into parent path + basename. */
static int vfs_split_parent(const char *abs, char *parent, char *base) {
    int len = 0;
    int cut = -1;
    int i;
    if (!abs || !parent || !base)
        return -1;
    while (abs[len])
        len++;
    for (i = len - 1; i >= 0; i--) {
        if (abs[i] == '/') {
            cut = i;
            break;
        }
    }
    if (cut < 0) {
        parent[0] = 0;
        i = 0;
        while (abs[i] && i < VFS_NAME - 1) {
            base[i] = abs[i];
            i++;
        }
        base[i] = 0;
        return 0;
    }
    i = 0;
    while (i < cut && i < VFS_NAME - 1) {
        parent[i] = abs[i];
        i++;
    }
    parent[i] = 0;
    i = 0;
    while (abs[cut + 1 + i] && i < VFS_NAME - 1) {
        base[i] = abs[cut + 1 + i];
        i++;
    }
    base[i] = 0;
    return 0;
}

/* Parent vnode + basename for a normalized absolute path (for
   create/mkdir/unlink under a mount). Parent "" means the root. */
static int vfs_mounted_parent_abs(const char *abs, struct vnode **parent_out,
                                  char *base, int basemax) {
    char par[VFS_NAME];
    char bn[VFS_NAME];
    struct vnode *par_vn;
    int i;
    if (!abs || !parent_out || !base || basemax < 2)
        return -1;
    if (vfs_split_parent(abs, par, bn) < 0)
        return -1;
    if (!bn[0])
        return -1;
    if (!par[0]) {
        par_vn = &ramfs_root;
    } else {
        par_vn = vfs_lookup_abs(par);
        if (!par_vn)
            return -1;
    }
    i = 0;
    while (bn[i] && i < basemax - 1) {
        base[i] = bn[i];
        i++;
    }
    base[i] = 0;
    *parent_out = par_vn;
    return 0;
}

int vfs_mount(const char *path, struct vnode *root) {
    char mp[VFS_NAME];
    int m;
    int free_slot = -1;
    int i;
    if (!path || !root || !root->ops)
        return -1;
    if (vfs_resolve_at("", path, mp, VFS_NAME) < 0)
        return -1;
    if (!mp[0])
        return -1; /* cannot mount on / */
    for (m = 0; m < VFS_MAX_MOUNTS; m++) {
        if (mounts[m].used && streq(mounts[m].path, mp))
            return -1;
        if (!mounts[m].used && free_slot < 0)
            free_slot = m;
    }
    if (free_slot < 0)
        return -1;
    i = 0;
    while (mp[i] && i < VFS_NAME - 1) {
        mounts[free_slot].path[i] = mp[i];
        i++;
    }
    mounts[free_slot].path[i] = 0;
    mounts[free_slot].root = root;
    mounts[free_slot].used = 1;
    return 0;
}

int vfs_unmount(const char *path) {
    char mp[VFS_NAME];
    int m;
    if (!path)
        return -1;
    if (vfs_resolve_at("", path, mp, VFS_NAME) < 0)
        return -1;
    for (m = 0; m < VFS_MAX_MOUNTS; m++) {
        if (mounts[m].used && streq(mounts[m].path, mp)) {
            mounts[m].used = 0;
            mounts[m].root = 0;
            mounts[m].path[0] = 0;
            return 0;
        }
    }
    return -1;
}

int vfs_mount_list(char *out, int max) {
    int pos = 0;
    int m;
    if (!out || max <= 0)
        return -1;
    for (m = 0; m < VFS_MAX_MOUNTS; m++) {
        int len = 0;
        int i = 0;
        if (!mounts[m].used)
            continue;
        while (mounts[m].path[len])
            len++;
        if (pos + len + 2 >= max)
            break;
        out[pos++] = '/';
        while (mounts[m].path[i])
            out[pos++] = mounts[m].path[i++];
        out[pos++] = '\n';
    }
    out[pos] = 0;
    return pos;
}

/* List only entries directly under cwd (one path segment) */
int vfs_list_cwd(char *out, int max) {
    /* #131: when the cwd is under a mount, list via that fs. */
    {
        char mabs[VFS_NAME];
        const char *rel = NULL;
        struct vnode *mvn;
        if (max > 0 && vfs_resolve(".", mabs, VFS_NAME) == 0 &&
            vfs_under_mount(mabs, &rel) >= 0) {
            mvn = vfs_lookup_abs(mabs);
            if (!mvn || !mvn->ops || !mvn->ops->readdir)
                return -1;
            return mvn->ops->readdir(mvn, out, (uint32_t)max);
        }
    }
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
    /* #131: paths under a mount are served by the mounted fs. */
    {
        struct vnode *mvn = NULL;
        int n;
        if (vfs_mounted_lookup(path, &mvn)) {
            if (!mvn || !mvn->ops || !mvn->ops->read || max <= 1)
                return -1;
            n = mvn->ops->read(mvn, (uint8_t *)buf, (uint32_t)(max - 1), 0);
            if (n < 0)
                return -1;
            buf[n] = 0;
            return n;
        }
    }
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
    /* #131: paths under a mount are served by the mounted fs. */
    {
        struct vnode *mvn = NULL;
        int n;
        if (vfs_mounted_lookup(path, &mvn)) {
            if (!mvn || !mvn->ops || !mvn->ops->read || max < 0)
                return -1;
            n = mvn->ops->read(mvn, buf, (uint32_t)max, 0);
            return n;
        }
    }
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
    /* #131: paths under a mount are served by the mounted fs. */
    {
        char mabs[VFS_NAME];
        const char *rel = NULL;
        if (data && vfs_resolve(path, mabs, VFS_NAME) == 0 &&
            vfs_under_mount(mabs, &rel) >= 0) {
            struct vnode *mvn = vfs_lookup_abs(mabs);
            int wlen = len;
            int w;
            if (!mvn) {
                struct vnode *par = NULL;
                char base[VFS_NAME];
                if (vfs_mounted_parent_abs(mabs, &par, base, VFS_NAME) < 0)
                    return -1;
                if (!par || !par->ops || !par->ops->create)
                    return -1;
                if (par->ops->create(par, base) < 0)
                    return -1;
                mvn = vfs_lookup_abs(mabs);
                if (!mvn)
                    return -1;
            }
            if (!mvn->ops || !mvn->ops->write)
                return -1;
            if (wlen < 0) {
                wlen = 0;
                while (data[wlen] && wlen < VFS_MAX_SIZE - 1)
                    wlen++;
            }
            if (wlen > VFS_MAX_SIZE - 1)
                wlen = VFS_MAX_SIZE - 1;
            w = mvn->ops->write(mvn, (const uint8_t *)data, (uint32_t)wlen, 0);
            return (w == wlen) ? 0 : -1;
        }
    }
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
    /* No intermediate buffer: vfs_set_ex copies straight from
     * data into the file's static storage. (A 128 KiB stack tmp
     * here overflowed the 16 KiB kernel stack -> triple fault.) */
    vfs_set_ex(abs, data, len, is_dir);
    return 0;
}

int vfs_put_blob(const char *path, const uint8_t *data, uint32_t len) {
    /* #131: paths under a mount are served by the mounted fs. */
    {
        char mabs[VFS_NAME];
        const char *rel = NULL;
        if (path && data && vfs_resolve(path, mabs, VFS_NAME) == 0 &&
            vfs_under_mount(mabs, &rel) >= 0) {
            struct vnode *mvn = vfs_lookup_abs(mabs);
            int w;
            if (!mvn) {
                struct vnode *par = NULL;
                char base[VFS_NAME];
                if (vfs_mounted_parent_abs(mabs, &par, base, VFS_NAME) < 0)
                    return -1;
                if (!par || !par->ops || !par->ops->create)
                    return -1;
                if (par->ops->create(par, base) < 0)
                    return -1;
                mvn = vfs_lookup_abs(mabs);
                if (!mvn)
                    return -1;
            }
            if (!mvn->ops || !mvn->ops->write)
                return -1;
            w = mvn->ops->write(mvn, data, len, 0);
            return (w >= 0 && (uint32_t)w == len) ? 0 : -1;
        }
    }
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
    /* #131: paths under a mount are served by the mounted fs. */
    {
        char mabs[VFS_NAME];
        const char *rel = NULL;
        if (path && vfs_resolve(path, mabs, VFS_NAME) == 0 &&
            vfs_under_mount(mabs, &rel) >= 0) {
            struct vnode *par = NULL;
            char base[VFS_NAME];
            if (vfs_mounted_parent_abs(mabs, &par, base, VFS_NAME) < 0)
                return -1;
            if (!par || !par->ops || !par->ops->mkdir)
                return -1;
            return par->ops->mkdir(par, base);
        }
    }
    char abs[VFS_NAME];
    if (vfs_resolve(path, abs, VFS_NAME) < 0) return -1;
    if (!abs[0]) return -1;
    if (!parent_perm_ok(abs, VFS_PERM_W)) return -1;
    if (find_exact(abs) >= 0) {
        int idx = find_exact(abs);
        if (files[idx].is_dir) return 0;
        return -1; /* exists as file */
    }
    vfs_set_ex(abs, "(dir)\n", -1, 1);
    return 0;
}

int vfs_chdir(const char *path) {
    /* #131: paths under a mount are served by the mounted fs. */
    {
        char mabs[VFS_NAME];
        const char *rel = NULL;
        if (path && path[0] && vfs_resolve(path, mabs, VFS_NAME) == 0 &&
            vfs_under_mount(mabs, &rel) >= 0) {
            struct vnode *mvn = vfs_lookup_abs(mabs);
            int i;
            if (!mvn || !(mvn->flags & VN_DIR))
                return -1;
            i = 0;
            while (mabs[i] && i < VFS_NAME - 1) {
                cwd[i] = mabs[i];
                i++;
            }
            cwd[i] = 0;
            return 0;
        }
    }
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
    /* #131: paths under a mount are served by the mounted fs. */
    {
        char mabs[VFS_NAME];
        const char *rel = NULL;
        if (path && vfs_resolve(path, mabs, VFS_NAME) == 0 &&
            vfs_under_mount(mabs, &rel) >= 0) {
            struct vnode *par = NULL;
            char base[VFS_NAME];
            if (vfs_mounted_parent_abs(mabs, &par, base, VFS_NAME) < 0)
                return -1;
            if (!par || !par->ops || !par->ops->unlink)
                return -1;
            return par->ops->unlink(par, base);
        }
    }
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
    out->ops = 0; /* metadata view: no ops */
    out->data = 0;
    out->refcount = 0;
    out->flags = files[idx].is_dir ? VN_DIR : 0;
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
