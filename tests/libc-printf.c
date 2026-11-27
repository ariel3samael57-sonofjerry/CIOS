#include <stdio.h>
#include <stdarg.h>
#include <string.h>

static int vsnprintf_test(const char *format, va_list args, char *buf, size_t len) {
    int result = vsnprintf(buf, len, format, args);
    if (result >= 0 && result < len) {
        buf[result] = '\0';
    } else {
        buf[0] = '\0';
    }
    return result;
}

int main() {
    char buffer[100];
    va_list args;

    // Test case 1: Basic string
    va_start(args, "Hello, %s!");
    int result1 = vsnprintf_test("Hello, %s!", args, buffer, sizeof(buffer));
    va_end(args);
    if (strcmp(buffer, "Hello, world!") != 0 || result1 != 13) {
        return 1;
    }

    // Test case 2: Integer
    va_start(args, "%d");
    int result2 = vsnprintf_test("%d", args, buffer, sizeof(buffer));
    va_end(args);
    if (strcmp(buffer, "123") != 0 || result2 != 3) {
        return 1;
    }

    // Test case 3: Floating point
    va_start(args, "%f");
    int result3 = vsnprintf_test("%f", args, buffer, sizeof(buffer));
    va_end(args);
    if (strcmp(buffer, "0.000000") != 0 || result3 != 8) {
        return 1;
    }

    return 0;
}
