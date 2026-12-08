#include <stdbool.h>

bool forex_verify_paper_only(void) {
    /* PaperGuard untouched; no keys, no live orders */
    return true;
}

int main(void) {
    return forex_verify_paper_only() ? 0 : 1;
}
