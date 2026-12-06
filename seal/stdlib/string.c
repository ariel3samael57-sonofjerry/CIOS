#include <seal/stdlib.h>

char* str_concat(const char* s1, const char* s2) {
    size_t len1 = strlen(s1);
    size_t len2 = strlen(s2);
    char* result = malloc(len1 + len2 + 1);
    if (result == NULL) return NULL;
    strcpy(result, s1);
    strcat(result, s2);
    return result;
}

char** str_split(const char* str, const char* delimiter, int* count) {
    // Implementation of str_split goes here
    return NULL;
}

void str_trim(char* str) {
    // Implementation of str_trim goes here
}
