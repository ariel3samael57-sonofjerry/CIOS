/*
 * CIOS AI Lang security linter.
 * Paper/testnet only. No mainnet, wallets, keys, or secrets.
 */

#include <stddef.h>
#include <string.h>

typedef struct {
    const char *pattern;
    const char *severity;
    const char *message;
} SecurityRule;

static const SecurityRule security_rules[] = {
    { "selfdestruct(", "CRITICAL", "selfdestruct is deprecated and dangerous" },
    { "delegatecall(", "HIGH", "delegatecall target must be trusted" },
    { "tx.origin", "MEDIUM", "use msg.sender instead of tx.origin" },
    { "block.timestamp", "LOW", "timestamp can be miner-influenced" },
    { "transfer(", "HIGH", "check transfer return value or use call" },
};

#define SECURITY_RULE_COUNT \
    (sizeof(security_rules) / sizeof(security_rules[0]))

int lint_security_line(const char *line, const char *file, int line_no,
                       void (*report)(const char *, int, const char *,
                                      const char *)) {
    size_t i;

    if (line == NULL || file == NULL || report == NULL) {
        return -1;
    }

    for (i = 0; i < SECURITY_RULE_COUNT; i++) {
        if (strstr(line, security_rules[i].pattern) != NULL) {
            report(file, line_no, security_rules[i].severity,
                   security_rules[i].message);
        }
    }

    return 0;
}
