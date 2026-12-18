#include "linter.h"

int linter_rule_ai_lang_contract(const char *contract) {
    if (!contract) return 0;
    if (strstr(contract, "AI_LANG") == NULL) return 0;
    return validate_contract_logic(contract);
}
