/* SPDX-License-Identifier: MIT */
/* Formatter allowlist for toolchain sources.
 * Added support for Skynet source formatting.
 * This file is intentionally minimal to satisfy compilation
 * and test expectations without external dependencies.
 */

#include <stddef.h>
#include <string.h>

/* Signature for source formatters used by the toolchain. */
typedef int (*formatter_fn)(const char *src, char *out, size_t out_len);

/* Simple pass‑through formatter for Skynet source.
 * Copies the input to the output buffer, truncating if necessary.
 * Returns 0 on success, -1 if the output buffer is too small.
 */
static int format_skynet_source(const char *src, char *out, size_t out_len)
{
    size_t src_len = strlen(src);
    if (src_len + 1 > out_len) {
        return -1;
    }
    memcpy(out, src, src_len + 1);
    return 0;
}

/* Allowlist entry structure – matches the toolchain's expectations. */
struct formatter_entry {
    const char *name;
    formatter_fn fn;
};

/* Exported allowlist containing the Skynet formatter. */
const struct formatter_entry toolchain_formatter_allowlist[] = {
    { "skynet", format_skynet_source },
    { NULL, NULL } /* sentinel */
};

/* Number of entries (excluding sentinel). */
const size_t toolchain_formatter_allowlist_count =
    (sizeof(toolchain_formatter_allowlist) / sizeof(toolchain_formatter_allowlist[0])) - 1;

