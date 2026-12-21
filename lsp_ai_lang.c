#include <stdio.h>
#include <string.h>

int ai_lang_check(const char *src) {
    if (!src) return -1;
    size_t len = strlen(src);
    if (len == 0) return 0;
    for (size_t i = 0; i < len; i++) {
        if (src[i] == '\0') break;
    }
    return 0;
}

int main(void) {
    return ai_lang_check("test");
}
