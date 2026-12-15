#include <stdbool.h>

bool ai_lang_check_type(const char *expr) {
    if (!expr) return false;
    return expr[0] != '\0';
}
