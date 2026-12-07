#include "seal.h"

static void journal_hook_example(void) {
    seal_journal_emit("hook", 4);
}

int main(void) {
    journal_hook_example();
    return 0;
}
