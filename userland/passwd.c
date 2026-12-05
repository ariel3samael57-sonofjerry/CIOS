#include <stdio.h>
#include <string.h>

struct passwd {
    char *pw_name;
    char *pw_passwd;
    uid_t pw_uid;
    gid_t pw_gid;
    char *pw_gecos;
    char *pw_dir;
    char *pw_shell;
};

int parse_passwd(const char *line, struct passwd *pwd) {
    char *copy = strdup(line);
    if (!copy) return -1;
    char *base = copy;

    char *f0 = strsep(&copy, ":");
    char *f1 = strsep(&copy, ":");
    char *f2 = strsep(&copy, ":");
    char *f3 = strsep(&copy, ":");
    char *f4 = strsep(&copy, ":");
    char *f5 = strsep(&copy, ":");
    char *f6 = strsep(&copy, ":");
    if (!f0 || !f1 || !f2 || !f3 || !f4 || !f5 || !f6) { free(base); return -1; }
    pwd->pw_name = f0; pwd->pw_passwd = f1;
    pwd->pw_uid = (uid_t)strtol(f2, NULL, 10);
    pwd->pw_gid = (gid_t)strtol(f3, NULL, 10);
    pwd->pw_gecos = f4; pwd->pw_dir = f5; pwd->pw_shell = f6;

    free(base);
    return 0;
}

int main() {
    const char *line = "root:x:0:0:root:/root:/bin/bash";
    struct passwd pwd;
    if (parse_passwd(line, &pwd)) {
        fprintf(stderr, "Failed to parse line\n");
        return 1;
    }
    printf("Name: %s\n", pwd.pw_name);
    printf("Passwd: %s\n", pwd.pw_passwd);
    printf("UID: %u\n", pwd.pw_uid);
    printf("GID: %u\n", pwd.pw_gid);
    printf("GECOS: %s\n", pwd.pw_gecos);
    printf("Dir: %s\n", pwd.pw_dir);
    printf("Shell: %s\n", pwd.pw_shell);
    return 0;
}
