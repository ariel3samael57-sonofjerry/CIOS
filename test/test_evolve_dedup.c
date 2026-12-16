#include <assert.h>
#include <string.h>

/* paper-only uniqueness filter test */
static int dedup(const char *a, const char *b) {
    return strcmp(a, b) == 0;
}

int main(void) {
    assert(dedup("cand1", "cand1") == 1);
    assert(dedup("cand1", "cand2") == 0);
    return 0;
}
