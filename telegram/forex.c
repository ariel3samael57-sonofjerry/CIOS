#include "kernel.h"

int forex_skill(const char *cmd, scoreboard_t *sb) {
    if (!cmd || cmd[0] != '/') return -1;
    if (proof_gate(sb) != 0) return -2;
    if (strcmp(cmd, "/forex") == 0) {
        sb->score++;
        return 0;
    }
    return -3;
}
