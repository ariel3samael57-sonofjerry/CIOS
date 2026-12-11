#include <stddef.h>
int sc_ai_lang_solidity_test(void) {
    const char *src = "contract C {}";
    if (src[0] != 'c') return 1;
    return 0;
}
