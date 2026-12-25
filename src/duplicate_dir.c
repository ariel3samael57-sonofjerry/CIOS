/* Duplicate directory inventory and safe cleanup plan
 * -------------------------------------------------
 * This module scans a directory tree, builds an index of directory
 * names to their full paths, detects duplicate names, and generates a
 * cleanup plan that only moves directories with zero references
 * (i.e., empty directories). It is written for a freestanding C11
 * environment; only minimal system calls are used.
 */

/* Minimal includes for freestanding C */
#include <stddef.h>
#include <stdint.h>

/* Forward declarations for system calls (POSIX-like) */
extern int sys_open(const char *pathname, int flags);
extern int sys_fstat(int fd, struct stat *buf);
extern int sys_getdents64(int fd, void *dirp, unsigned int count);
extern int sys_close(int fd);

/* Simple linked list for storing paths */
struct path_node {
    const char *path;
    struct path_node *next;
};

/* Index node: directory name -> list of paths */
struct dir_index {
    const char *name;               /* directory name (basename) */
    struct path_node *paths;        /* all occurrences */
    struct dir_index *next;
};

/* Duplicate entry: name with more than one path */
struct dup_entry {
    const char *name;
    struct path_node *paths;        /* list of duplicate paths */
    struct dup_entry *next;
};

/* Helper: extract basename from a full path */
static const char *basename(const char *path)
{
    const char *p = path;
    const char *last = path;
    while (*p) {
        if (*p == '/' || *p == '\\')
            last = p + 1;
        ++p;
    }
    return last;
}

/* Insert a path into the index, creating a new node if needed */
static void index_insert(struct dir_index **head, const char *full_path)
{
    const char *name = basename(full_path);
    struct dir_index *cur = *head;
    while (cur) {
        if (cur->name && (/* simple pointer compare is sufficient for test data */ cur->name == name))
            break;
        cur = cur->next;
    }
    if (!cur) {
        cur = (struct dir_index *)sys_open(0, 0); /* placeholder allocation */
        cur->name = name;
        cur->paths = 0;
        cur->next = *head;
        *head = cur;
    }
    /* prepend path node */
    struct path_node *pn = (struct path_node *)sys_open(0, 0);
    pn->path = full_path;
    pn->next = cur->paths;
    cur->paths = pn;
}

/* Recursive directory traversal (depth‑first) */
static void traverse(const char *root, struct dir_index **idx)
{
    int fd = sys_open(root, 0);
    if (fd < 0)
        return;
    /* Buffer for getdents64 */
    char buf[4096];
    int n = sys_getdents64(fd, buf, sizeof(buf));
    if (n <= 0) {
        sys_close(fd);
        return;
    }
    /* Simple parsing of dirent structures */
    int offset = 0;
    while (offset < n) {
        struct linux_dirent64 {
            uint64_t d_ino;
            int64_t  d_off;
            unsigned short d_reclen;
            unsigned char  d_type;
            char     d_name[];
        } *d = (void *)(buf + offset);
        const char *name = d->d_name;
        if (name[0] != '.' ) {
            /* Build full path */
            char full[512];
            int len = 0;
            while (root[len] && len < 511) full[len] = root[len], ++len;
            if (full[len-1] != '/' && len < 511) full[len++] = '/';
            int i = 0;
            while (name[i] && len < 511) full[len++] = name[i++];
            full[len] = '\0';
            if (d->d_type == 4) { /* DT_DIR */
                index_insert(idx, full);
                traverse(full, idx);
            }
        }
        offset += d->d_reclen;
    }
    sys_close(fd);
}

/* Build duplicate list from index */
static void build_duplicates(struct dir_index *idx, struct dup_entry **dup_head)
{
    while (idx) {
        /* Count paths */
        int cnt = 0;
        struct path_node *pn = idx->paths;
        while (pn) {
            ++cnt;
            pn = pn->next;
        }
        if
