#include <stdbool.h>

bool ai_lang_typecheck(const char *contract) {
    if (!contract) return false;
    /* basic extension: accept only non-empty for testnet */
    return contract[0] != '\0';
}
