#include <stdio.h>
#include <string.h>
#include <stdlib.h>

typedef struct {
    const char *host;
    int port;
    int expected_open;
} PortCheck;

typedef struct {
    const char *path;
    int expected_perm;
} PermCheck;

static const PortCheck port_checks[] = {
    {"127.0.0.1", 22, 1},
    {"127.0.0.1", 8080, 1},
    {"127.0.0.1", 3306, 0}
};

static const PermCheck perm_checks[] = {
    {"/etc/shadow", 0},
    {"/etc/passwd", 644},
    {"/var/lib/cios/secret.key", 600}
};

static int check_port(const char *host, int port, int expected_open) {
    char cmd[256];
    snprintf(cmd, sizeof(cmd), "nc -z -w 1 %s %d", host, port);
    int ret = system(cmd);
    int is_open = (ret == 0);
    if (is_open != expected_open) {
        printf("FAIL: port %d on %s expected %s, got %s\n", port, host, expected_open ? "open" : "closed", is_open ? "open" : "closed");
        return 1;
    }
    return 0;
}

static int check_perm(const char *path, int expected_perm) {
    char cmd[256];
    snprintf(cmd, sizeof(cmd), "stat -c %%a %s", path);
    FILE *f = popen(cmd, "r");
    if (!f) return 1;
    char buf[16];
    if (!fgets(buf, sizeof(buf), f)) {
        pclose(f);
        return 1;
    }
    pclose(f);
    int actual = (int)strtol(buf, NULL, 8);
    if (actual != expected_perm) {
        printf("FAIL: perm %s expected %o, got %o\n", path, expected_perm, actual);
        return 1;
    }
    return 0;
}

static int check_sshd_config(void) {
    FILE *f = fopen("/etc/ssh/sshd_config", "r");
    if (!f) return 1;
    char line[256];
    int found_key_only = 0;
    int found_password_no = 0;
    while (fgets(line, sizeof(line), f)) {
        if (strstr(line, "PubkeyAuthentication yes")) found_key_only = 1;
        if (strstr(line, "PasswordAuthentication no")) found_password_no = 1;
    }
    fclose(f);
    if (!found_key_only || !found_password_no) {
        printf("FAIL: sshd_config missing key-only or password-no\n");
        return 1;
    }
    return 0;
}

static int check_canary(void) {
    FILE *f = fopen("/tmp/cios_canary", "r");
    if (!f) {
        printf("INFO: canary not present (expected if removed)\n");
        return 0;
    }
    char buf[64];
    if (fgets(buf, sizeof(buf), f)) {
        if (strstr(buf, "CIOS_CANARY")) {
            printf("FAIL: canary still present\n");
            fclose(f);
            return 1;
        }
    }
    fclose(f);
    return 0;
}

int main(void) {
    int failures = 0;

    for (size_t i = 0; i < sizeof(port_checks)/sizeof(port_checks[0]); i++) {
        failures += check_port(port_checks[i].host, port_checks[i].port, port_checks[i].expected_open);
    }

    for (size_t i = 0; i < sizeof(perm_checks)/sizeof(perm_checks[0]); i++) {
        failures += check_perm(perm_checks[i].path, perm_checks[i].expected_perm);
    }

    failures += check_sshd_config();
    failures += check_canary();

    if (failures > 0) {
        printf("SELFTEST-1: %d failures\n", failures);
        return 1;
    }
    printf("SELFTEST-1: all checks passed\n");
    return 0;
}
