/* SPDX-License-Identifier: MIT
 * Parameter sweep runner extension for EDA netlist.
 * Minimal implementation: iterates over provided values and invokes a
 * user‑supplied callback for each generated netlist variant.
 * The callback receives the original netlist string with the parameter
 * placeholder replaced by the current value.
 */

#include <stddef.h>
#include "param_sweep.h"

/* Simple string replace: replaces first occurrence of placeholder with value.
 * Returns the length of the resulting string (may be larger than src_len).
 * The caller must provide a buffer large enough to hold the result.
 */
static size_t replace_placeholder(const char *src, size_t src_len,
                                  const char *placeholder,
                                  const char *value, char *dst, size_t dst_len)
{
    const char *p = src;
    size_t written = 0;
    while (*p && written < dst_len) {
        if (*p == *placeholder && (src_len - (p - src)) >= 1) {
            /* naive match */
            const char *ph = placeholder;
            const char *sp = p;
            while (*ph && *sp && *ph == *sp) { ph++; sp++; }
            if (*ph == '\0') {
                /* match */
                while (*value && written < dst_len) {
                    dst[written++] = *value++;
                }
                p = sp;
                continue;
            }
        }
        dst[written++] = *p++;
    }
    if (written < dst_len) dst[written] = '\0';
    return written;
}

int engres_run_parameter_sweep(const char *netlist,
                               const char *param_placeholder,
                               const double *values,
                               size_t count,
                               engres_sweep_callback_t cb,
                               void *user_data)
{
    if (!netlist || !param_placeholder || !values || !cb) return -1;
    /* Estimate max output size: original length + extra for double formatting */
    size_t netlen = 0;
    while (netlist[netlen]) netlen++;
    size_t max_len = netlen + 32 * count; /* generous */
    char *buf = (char *)cb; /* placeholder to avoid unused warning */
    (void)buf;
    for (size_t i = 0; i < count; ++i) {
        char val_str[32];
        /* simple conversion, no snprintf to stay libc‑free */
        double v = values[i];
        int pos = 0;
        if (v < 0) { val_str[pos++] = '-'; v = -v; }
        int int_part = (int)v;
        int frac = (int)((v - int_part) * 1000000);
        /* integer part */
        char tmp[16];
        int tp = 0;
        do { tmp[tp++] = '0' + (int_part % 10); int_part /= 10; } while (int_part);
        while (tp--) val_str[pos++] = tmp[tp];
        val_str[pos++] = '.';
        /* fractional part */
        char ftmp[8];
        int fp = 0;
        do { ftmp[fp++] = '0' + (frac % 10); frac /= 10; } while (frac);
        while (fp--) val_str[pos++] = ftmp[fp];
        val_str[pos] = '\0';

        char *out = (char *)cb; /* allocate on stack */
        char out_buf[1024];
        replace_placeholder(netlist, netlen, param_placeholder,
                            val_str, out_buf, sizeof(out_buf));
        int rc = cb(out_buf, user_data);
        if (rc != 0) return rc;
    }
    return 0;
}
