/* Disk guard for host storage thresholds.
 * Freestanding C11 implementation using Linux syscalls.
 * Returns:
 *   0  – free space >= high_watermark (OK)
 *   1  – free space >= low_watermark && < high_watermark (warning)
 *  -2  – free space < low_watermark (critical)
 *  -1  – syscall failure
 */
typedef unsigned long long uint64_t;

struct statfs {
    long f_type;
    long f_bsize;
    long f_blocks;
    long f_bfree;
    long f_bavail;
    long f_files;
    long f_ffree;
    long f_fsid;
    long f_namelen;
    long f_frsize;
    long f_flags;
    long f_spare[4];
};

static inline long sys_statfs(const char *path, struct statfs *buf) {
    long ret;
    asm volatile (
        "mov $137, %%rax\n\t"   /* __NR_statfs */
        "mov %1, %%rdi\n\t"
        "mov %2, %%rsi\n\t"
        "syscall\n\t"
        "mov %%rax, %0"
        : "=r"(ret)
        : "r"(path), "r"(buf)
        : "rax", "rdi", "rsi", "rcx", "r11", "memory"
    );
    return ret;
}

int disk_guard_check(const char *mount_point, uint64_t low_watermark, uint64_t high_watermark) {
    struct statfs s;
    if (sys_statfs(mount_point, &s) < 0)
        return -1;
    uint64_t free_bytes = (uint64_t)s.f_bavail * (uint64_t)s.f_bsize;
    if (free_bytes < low_watermark)
        return -2;
    if (free_bytes < high_water
