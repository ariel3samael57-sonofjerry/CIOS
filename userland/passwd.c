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
    if (!copy)
        return -1;

    pwd->pw_name = strsep(&copy, ":");
    pwd->pw_passwd = strsep(&copy, ":");
    pwd->pw_uid = (uid_t)strtol(strsep(&copy, ":"), NULL, 10);
    pwd->pw_gid = (gid_t)strtol(strsep(&copy, ":"), NULL, 10);
    pwd->pw_gecos = strsep(&copy, ":");
    pwd->pw_dir = strsep(&copy, ":");
    pwd->pw_shell = strsep(&copy, ":");

    free(copy);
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
