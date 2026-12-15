#include "seal.h"

int main(void) {
    if (!seal_journal_hook(0, 0)) return 1;
    return 0;
}
