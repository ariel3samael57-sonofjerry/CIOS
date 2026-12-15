#include "seal.h"
int main(void) {
    seal_log_hook(0, "test");
    return seal_log_count() == 1 ? 0 : 1;
}
