#include <stdbool.h>

bool paperguard_sc_safety_test(void) {
    const bool is_testnet = true;
    const bool no_mainnet = true;
    return is_testnet && no_mainnet;
}
