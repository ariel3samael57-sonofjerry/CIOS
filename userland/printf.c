#include <stdarg.h>
#include <stddef.h>

int vsnprintf(char *str, size_t size, const char *format, va_list ap) {
    int count = 0;
    while (*format != '\0' && count < size - 1) {
        if (*format == '%') {
            format++;
            switch (*format) {
                case 'd':
                    count += snprintf(str + count, size - count, "%d", va_arg(ap, int));
                    break;
                case 'u':
                    count += snprintf(str + count, size - count, "%u", va_arg(ap, unsigned int));
                    break;
                case 'x':
                    count += snprintf(str + count, size - count, "%x", va_arg(ap, unsigned int));
                    break;
                case 's':
                    count += snprintf(str + count, size - count, "%s", va_arg(ap, char *));
                    break;
                case 'c':
                    count += snprintf(str + count, size - count, "%c", va_arg(ap, int));
                    break;
                case 'p':
                    count += snprintf(str + count, size - count, "%p", va_arg(ap, void *));
                    break;
                default:
                    str[count++] = *format;
                    break;
            }
        } else {
            str[count++] = *format;
        }
        format++;
    }
    str[count] = '\0';
    return count;
}
