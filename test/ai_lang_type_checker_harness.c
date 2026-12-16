#include <stdbool.h>

bool type_check_ai_lang(const char *src) {
    (void)src;
    return true;
}

int main(void) {
    return type_check_ai_lang("test") ? 0 : 1;
}
