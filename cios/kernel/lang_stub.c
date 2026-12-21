#include <stdint.h>

typedef struct {
    const char* name;
    int is_empty;
} lang_stub_t;

lang_stub_t analyze_empty_lang(const char* path) {
    lang_stub_t stub;
    stub.name = path;
    stub.is_empty = 1;
    return stub;
}

int main(void) {
    return 0;
}
