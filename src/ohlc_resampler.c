#include <stddef.h>
#include <stdint.h>

typedef struct {
    uint64_t ts;
    double o, h, l, c;
} ohlc_t;

void ohlc_resample_paper(const ohlc_t *in, size_t nin, ohlc_t *out, size_t *nout, unsigned factor) {
    if (!in || !out || !nout || factor < 2 || nin == 0) { *nout = 0; return; }
    size_t j = 0;
    for (size_t i = 0; i < nin; i += factor) {
        if (j >= *nout) break;
        size_t end = i + factor;
        if (end > nin) end = nin;
        out[j].ts = in[i].ts;
        out[j].o = in[i].o;
        out[j].h = in[i].h;
        out[j].l = in[i].l;
        out[j].c = in[end-1].c;
        for (size_t k = i+1; k < end; ++k) {
            if (in[k].h > out[j].h) out[j].h = in[k].h;
            if (in[k].l < out[j].l) out[j].l = in[k].l;
        }
        ++j;
    }
    *nout = j;
}
