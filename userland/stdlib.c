#include <ctype.h>
#include <string.h>

long strtol(const char *nptr, char **endptr, int base) {
    long result = 0;
    const char *p = nptr;
    int sign = 1;

    // Skip whitespace
    while (isspace(*p)) p++;

    // Handle sign
    if (*p == '-') {
        sign = -1;
        p++;
    } else if (*p == '+') {
        p++;
    }

    // Process digits
    while (isdigit(*p) || isalpha(*p)) {
        int digit = isdigit(*p) ? (*p - '0') : ((*p - 'A' >= 10) ? (*p - 'A' + 10) : (*p - 'a' + 10));
        if (digit >= base) break;
        result = result * base + digit;
        p++;
    }

    if (endptr != NULL) *endptr = (char *)p;
    return sign * result;
}

int atoi(const char *str) {
    return (int)strtol(str, NULL, 10);
}
