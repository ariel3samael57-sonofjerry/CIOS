#include <stdint.h>
#include <string.h>

typedef struct {
    double equity;
    int64_t timestamp;
} EquityPoint;

int cios_generate_equity_curve_pdf(const EquityPoint *points, size_t count, uint8_t *out, size_t out_size, size_t *out_len) {
    if (!points || !out || !out_len || count == 0) return -1;
    if (count > 50) return -1;

    size_t pos = 0;
    const char *header = "%PDF-1.4\n";
    size_t hlen = strlen(header);
    if (out_size < hlen) return -1;
    memcpy(out, header, hlen);
    pos += hlen;

    for (size_t i = 0; i < count; i++) {
        char buf[64];
        int blen = 0;
        blen += (int)(buf[blen++] = 'M');
        blen += (int)(buf[blen++] = ' ');
        blen += (int)(buf[blen++] = (char)('0' + (points[i].equity / 100)));
        blen += (int)(buf[blen++] = ' ');
        blen += (int)(buf[blen++] = 'L');
        blen += (int)(buf[blen++] = ' ');
        blen += (int)(buf[blen++] = (char)('0' + (points[i].timestamp % 10)));
        buf[blen] = '\0';

        if (pos + (size_t)blen + 1 > out_size) return -1;
        memcpy(out + pos, buf, (size_t)blen);
        pos += (size_t)blen;
        out[pos++] = '\n';
    }

    const char *footer = "%%EOF\n";
    size_t flen = strlen(footer);
    if (pos + flen > out_size) return -1;
    memcpy(out + pos, footer, flen);
    pos += flen;

    *out_len = pos;
    return 0;
}
