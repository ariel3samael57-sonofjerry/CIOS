#include <stddef.h>

void anonymize_trade_log(char *buf, size_t len) {
    for (size_t i = 0; i < len; i++) {
        if (buf[i] == '0' && i + 1 < len && buf[i+1] == 'x') {
            for (size_t j = i; j < i + 42 && j < len; j++) buf[j] = '0';
        }
        if (buf[i] == '"') {
            size_t k = i + 1;
            while (k < len && buf[k] != '"') buf[k++] = '*';
        }
    }
}
