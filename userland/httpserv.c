/* CIOS Phase AL — HTTP server with path parser + static file */
#include "libc.h"

#define SYS_SOCKET 32
#define SYS_LISTEN 38
#define SYS_ACCEPT 39
#define SYS_SOCKCLOSE 36
#define SYS_OPEN 6
#define SYS_READ 7
#define SYS_CLOSE 8
#define SYS_VFS_LIST 43
#define SYS_CHDIR 44
#define SYS_GETCWD 45
#define SYS_WRITE_PATH 48
#define SYS_UNLINK 47
#define AF_INET 2
#define SOCK_STREAM 1

static long sock_socket(int d, int t) { return syscall3(SYS_SOCKET, d, t, 0); }
static long sock_listen(int fd, int b) { return syscall3(SYS_LISTEN, fd, b, 0); }
static long sock_accept(int fd) { return syscall3(SYS_ACCEPT, fd, 0, 0); }
static long sock_close(int fd) { return syscall3(SYS_SOCKCLOSE, fd, 0, 0); }
static long open_path(const char *p) { return syscall3(SYS_OPEN, (long)p, 0, 0); }
static long read_fd(int fd, void *b, long n) { return syscall3(SYS_READ, fd, (long)b, n); }
static long close_fd(int fd) { return syscall3(SYS_CLOSE, fd, 0, 0); }
static long vfs_list(char *b, long n) { return syscall3(SYS_VFS_LIST, (long)b, n, 0); }
static long chdir_path(const char *p) { return syscall3(SYS_CHDIR, (long)p, 0, 0); }
static long getcwd(char *b, long n) { return syscall3(SYS_GETCWD, (long)b, n, 0); }
static long write_path(const char *p, const char *b, long n) {
    return syscall3(SYS_WRITE_PATH, (long)p, (long)b, n);
}
static long unlink_path(const char *p) { return syscall3(SYS_UNLINK, (long)p, 0, 0); }

static const char *path_of(const char *req) {
    const char *p = req;
    while (*p && *p != ' ') p++;
    if (*p == ' ') p++;
    if (*p == '/') return p;
    return "/";
}

void _start(void) {
    write(1, "httpserv: Phase AL static+paths\n", 33);
    long l = sock_socket(AF_INET, SOCK_STREAM);
    if (l < 0) { write(1, "socket fail\n", 12); exit(1); }
    if (sock_listen((int)l, 2) < 0) write(1, "listen fail\n", 12);
    write(1, "httpserv: listening\n", 20);

    for (int i = 0; i < 5; i++) {
        long c = sock_accept((int)l);
        if (c < 0) continue;
        /* Phase AQ: save cwd, restore after request */
        char saved[128];
        long sl = getcwd(saved, 127);
        if (sl < 0) sl = 0;
        saved[sl] = 0;
        char buf[256];
        long n = read((int)c, buf, 255);
        if (n > 0) {
            buf[n] = 0;
            const char *path = path_of(buf);
            char hdr[128];
            int hi = 0;
            const char *prefix = "HTTP/1.0 200 OK\r\nContent-Type: text/plain\r\nX-Path: ";
            while (*prefix && hi < 120) hdr[hi++] = *prefix++;
            const char *pp = path;
            while (*pp && hi < 120) hdr[hi++] = *pp++;
            hdr[hi++] = '\r'; hdr[hi++] = '\n'; hdr[hi++] = '\r'; hdr[hi++] = '\n'; hdr[hi] = 0;
            int hlen = hi;
                        write((int)c, hdr, hlen);

            /* Phase AL: if path starts with /file/, try to serve from VFS */
            /* Phase AP: look for ?dir= in the request */
            {
                const char *q = buf;
                while (*q && !(*q == '?' && q[1]=='d' && q[2]=='i' && q[3]=='r' && q[4]=='=')) q++;
                if (*q == '?') {
                    q += 5;
                    char dir[64];
                    int di = 0;
                    while (*q && *q != ' ' && *q != '&' && di < 63) dir[di++] = *q++;
                    dir[di] = 0;
                    if (di) chdir_path(dir);
                }
            }
            const char *status = 0;
            /* Phase AU: ?put=name + body after blank line writes content */
            {
                const char *q = buf;
                while (*q && !(*q=='?' && q[1]=='p' && q[2]=='u' && q[3]=='t' && q[4]=='=')) q++;
                if (*q == '?') {
                    q += 5;
                    char name[64];
                    int ni = 0;
                    while (*q && *q != ' ' && *q != '&' && ni < 63) name[ni++] = *q++;
                    name[ni] = 0;
                    /* find blank line */
                    const char *body = buf;
                    while (*body && !(*body=='\r' && body[1]=='\n' && body[2]=='\r' && body[3]=='\n')) body++;
                    if (*body) body += 4;
                    else body = "";
                    int blen = 0; while (body[blen] && blen < 400) blen++;
                    if (ni) {
                        if (write_path(name, body, blen) >= 0) status = "written\n";
                        else status = "error\n";
                    }
                }
            }
            /* Phase BC: ?uniq=name collapses consecutive duplicates */
            {
                const char *q = buf;
                while (*q && !(*q=='?' && q[1]=='u' && q[2]=='n' && q[3]=='i' && q[4]=='q' && q[5]=='=')) q++;
                if (*q == '?') {
                    q += 6;
                    char name[64];
                    int ni = 0;
                    while (*q && *q != ' ' && *q != '&' && ni < 63) name[ni++] = *q++;
                    name[ni] = 0;
                    long f = open_path(name);
                    if (f >= 0) {
                        char fbuf[512];
                        long rn = read_fd((int)f, fbuf, 511);
                        close_fd((int)f);
                        if (rn > 0) {
                            fbuf[rn] = 0;
                            char *prev = 0;
                            char *p = fbuf;
                            while (*p) {
                                char *s = p;
                                while (*p && *p != '\n') p++;
                                char sv = *p; *p = 0;
                                int same = 0;
                                if (prev) {
                                    const char *a = prev, *b = s;
                                    while (*a && *b && *a == *b) { a++; b++; }
                                    same = (*a == 0 && *b == 0);
                                }
                                if (!same) {
                                    write((int)c, s, p - s);
                                    write((int)c, "\n", 1);
                                    prev = s;
                                }
                                if (sv) p++; else break;
                            }
                        }
                        status = "uniq\n";
                    } else {
                        write((int)c, "missing\n", 8);
                        status = "error\n";
                    }
                }
            }
            /* Phase BB: ?sort=name returns sorted lines */
            {
                const char *q = buf;
                while (*q && !(*q=='?' && q[1]=='s' && q[2]=='o' && q[3]=='r' && q[4]=='t' && q[5]=='=')) q++;
                if (*q == '?') {
                    q += 6;
                    char name[64];
                    int ni = 0;
                    while (*q && *q != ' ' && *q != '&' && ni < 63) name[ni++] = *q++;
                    name[ni] = 0;
                    long f = open_path(name);
                    if (f >= 0) {
                        char fbuf[512];
                        long rn = read_fd((int)f, fbuf, 511);
                        close_fd((int)f);
                        if (rn > 0) {
                            fbuf[rn] = 0;
                            char *lines[32];
                            int nl = 0;
                            char *p = fbuf;
                            while (*p && nl < 32) {
                                lines[nl++] = p;
                                while (*p && *p != '\n') p++;
                                if (*p == '\n') { *p = 0; p++; }
                            }
                            for (int i = 0; i < nl; i++)
                                for (int j = i + 1; j < nl; j++) {
                                    const char *a = lines[i], *b = lines[j];
                                    while (*a && *b && *a == *b) { a++; b++; }
                                    if ((unsigned char)*a > (unsigned char)*b) {
                                        char *tmp = lines[i]; lines[i] = lines[j]; lines[j] = tmp;
                                    }
                                }
                            for (int i = 0; i < nl; i++) {
                                write((int)c, lines[i], 64);
                                write((int)c, "\n", 1);
                            }
                        }
                        status = "sort\n";
                    } else {
                        write((int)c, "missing\n", 8);
                        status = "error\n";
                    }
                }
            }
            /* Phase BA: ?tail=name returns last 5 lines */
            {
                const char *q = buf;
                while (*q && !(*q=='?' && q[1]=='t' && q[2]=='a' && q[3]=='i' && q[4]=='l' && q[5]=='=')) q++;
                if (*q == '?') {
                    q += 6;
                    char name[64];
                    int ni = 0;
                    while (*q && *q != ' ' && *q != '&' && ni < 63) name[ni++] = *q++;
                    name[ni] = 0;
                    long f = open_path(name);
                    if (f >= 0) {
                        char fbuf[512];
                        long rn = read_fd((int)f, fbuf, 511);
                        close_fd((int)f);
                        if (rn > 0) {
                            fbuf[rn] = 0;
                            int total = 0;
                            char *p = fbuf;
                            while (*p) { if (*p == '\n') total++; p++; }
                            if (rn > 0 && fbuf[rn-1] != '\n') total++;
                            int skip = total - 5; if (skip < 0) skip = 0;
                            int seen = 0;
                            p = fbuf;
                            while (*p) {
                                char *s = p;
                                while (*p && *p != '\n') p++;
                                if (seen >= skip) {
                                    write((int)c, s, p - s);
                                    write((int)c, "\n", 1);
                                }
                                seen++;
                                if (*p == '\n') p++;
                            }
                        }
                        status = "tail\n";
                    } else {
                        write((int)c, "missing\n", 8);
                        status = "error\n";
                    }
                }
            }
            /* Phase AZ: ?head=name returns first 5 lines */
            {
                const char *q = buf;
                while (*q && !(*q=='?' && q[1]=='h' && q[2]=='e' && q[3]=='a' && q[4]=='d' && q[5]=='=')) q++;
                if (*q == '?') {
                    q += 6;
                    char name[64];
                    int ni = 0;
                    while (*q && *q != ' ' && *q != '&' && ni < 63) name[ni++] = *q++;
                    name[ni] = 0;
                    long f = open_path(name);
                    if (f >= 0) {
                        char fbuf[512];
                        long rn = read_fd((int)f, fbuf, 511);
                        close_fd((int)f);
                        if (rn > 0) {
                            fbuf[rn] = 0;
                            int lines = 0;
                            char *p = fbuf;
                            while (*p && lines < 5) {
                                char *s = p;
                                while (*p && *p != '\n') p++;
                                write((int)c, s, p - s);
                                write((int)c, "\n", 1);
                                lines++;
                                if (*p == '\n') p++;
                            }
                        }
                        status = "head\n";
                    } else {
                        write((int)c, "missing\n", 8);
                        status = "error\n";
                    }
                }
            }
            /* Phase AY: ?stat=name returns size and type */
            {
                const char *q = buf;
                while (*q && !(*q=='?' && q[1]=='s' && q[2]=='t' && q[3]=='a' && q[4]=='t' && q[5]=='=')) q++;
                if (*q == '?') {
                    q += 6;
                    char name[64];
                    int ni = 0;
                    while (*q && *q != ' ' && *q != '&' && ni < 63) name[ni++] = *q++;
                    name[ni] = 0;
                    long f = open_path(name);
                    if (f >= 0) {
                        char fbuf[512];
                        long rn = read_fd((int)f, fbuf, 511);
                        close_fd((int)f);
                        if (rn < 0) rn = 0;
                        write((int)c, "type=file size=", 15);
                        /* print size */
                        if (rn == 0) write((int)c, "0", 1);
                        else {
                            char tmp[16]; int ti = 0; long v = rn;
                            while (v && ti < 15) { tmp[ti++] = '0' + (v % 10); v /= 10; }
                            while (ti) { char cch = tmp[--ti]; write((int)c, &cch, 1); }
                        }
                        write((int)c, "\n", 1);
                        status = "stat\n";
                    } else {
                        write((int)c, "type=missing\n", 13);
                        status = "error\n";
                    }
                }
            }
            /* Phase AX: ?find=pat searches the request path or a default file */
            {
                const char *q = buf;
                while (*q && !(*q=='?' && q[1]=='f' && q[2]=='i' && q[3]=='n' && q[4]=='d' && q[5]=='=')) q++;
                if (*q == '?') {
                    q += 6;
                    char pat[64];
                    int pi = 0;
                    while (*q && *q != ' ' && *q != '&' && pi < 63) pat[pi++] = *q++;
                    pat[pi] = 0;
                    /* search README.md as a simple demo */
                    long f = open_path("README.md");
                    if (f >= 0) {
                        char fbuf[512];
                        long rn = read_fd((int)f, fbuf, 511);
                        close_fd((int)f);
                        if (rn > 0) {
                            fbuf[rn] = 0;
                            char *p = fbuf;
                            while (*p) {
                                char *s = p;
                                while (*p && *p != '\n') p++;
                                char sv = *p; *p = 0;
                                int ok = 0;
                                for (int i = 0; s[i]; i++) {
                                    int m = 1;
                                    for (int j = 0; pat[j]; j++)
                                        if (s[i+j] != pat[j]) { m = 0; break; }
                                    if (m) { ok = 1; break; }
                                }
                                if (ok) { write((int)c, s, p - s); write((int)c, "\n", 1); }
                                if (sv) p++; else break;
                            }
                        }
                    } else {
                        write((int)c, "find: no file\n", 14);
                    }
                    status = "found\n";
                }
            }
            /* Phase AW: ?rm=name unlinks the file */
            {
                const char *q = buf;
                while (*q && !(*q=='?' && q[1]=='r' && q[2]=='m' && q[3]=='=')) q++;
                if (*q == '?') {
                    q += 4;
                    char name[64];
                    int ni = 0;
                    while (*q && *q != ' ' && *q != '&' && ni < 63) name[ni++] = *q++;
                    name[ni] = 0;
                    if (ni) {
                        if (unlink_path(name) >= 0) status = "removed\n";
                        else status = "error\n";
                    }
                }
            }
            /* Phase AT: ?create=name creates an empty file */
            {
                const char *q = buf;
                while (*q && !(*q=='?' && q[1]=='c' && q[2]=='r' && q[3]=='e' && q[4]=='a' && q[5]=='t' && q[6]=='e' && q[7]=='=')) q++;
                if (*q == '?') {
                    q += 8;
                    char name[64];
                    int ni = 0;
                    while (*q && *q != ' ' && *q != '&' && ni < 63) name[ni++] = *q++;
                    name[ni] = 0;
                    if (ni) {
                        if (write_path(name, "", 0) >= 0) status = "created\n";
                        else status = "error\n";
                    }
                }
            }
            /* Phase AM: /file or /file/ lists a few known names */
            if ((path[0]=='/' && path[1]=='f' && path[2]=='i' && path[3]=='l' && path[4]=='e' && (path[5]==0 || path[5]=='/' && path[6]==0)) ||
                (path[0]=='/' && path[1]=='l' && path[2]=='s')) {
                {
                    char lbuf[512];
                    long ln = vfs_list(lbuf, 511);
                    if (ln > 0) write((int)c, lbuf, ln);
                    else write((int)c, "(empty)\n", 8);
                }
            } else if (path[0]=='/' && path[1]=='f' && path[2]=='i' && path[3]=='l' && path[4]=='e' && path[5]=='/') {
                const char *vfspath = path + 6;
                long f = open_path(vfspath);
                if (f >= 0) {
                    char fbuf[512];
                    long rn = read_fd((int)f, fbuf, 511);
                    if (rn > 0) write((int)c, fbuf, rn);
                    else write((int)c, "(empty)\n", 8);
                    close_fd((int)f);
                } else {
                    write((int)c, "404 not found\n", 14);
                }
            } else if (path[0]=='/' && path[1]=='v' && path[2]=='e' && path[3]=='r') {
                write((int)c, "CIOS 0.82\n", 10);
            } else if (path[0]=='/' && path[1]=='p' && path[2]=='i' && path[3]=='d') {
                write((int)c, "pid=1\n", 6);
            } else {
                write((int)c, "CIOS 0.82 httpserv\n", 19);
            }
            if (status) write((int)c, status, 8);
            write(1, "httpserv: served ", 17);
            write(1, path, 12);
            write(1, "\n", 1);
        }
        close((int)c);
        if (sl > 0) chdir_path(saved);
    }
    sock_close((int)l);
    write(1, "httpserv: done\n", 15);
    exit(0);
}
