#include <stdint.h>
#include "include/kernel.h"

/* Multiboot2 info: size at +0; tags start at +8 */
#define MB2_TAG_END 0
#define MB2_TAG_CMDLINE 1

static char g_cmdline[256];
static int g_have_cmdline;

void mb2_parse(uint64_t mb2_info) {
    g_have_cmdline = 0;
    g_cmdline[0] = 0;
    if (!mb2_info) return;
    uint8_t *base = (uint8_t *)(uintptr_t)mb2_info;
    /* skip total_size + reserved */
    uint8_t *p = base + 8;
    for (;;) {
        uint32_t type = *(uint32_t *)p;
        uint32_t size = *(uint32_t *)(p + 4);
        if (type == MB2_TAG_END) break;
        if (type == MB2_TAG_CMDLINE && size > 8) {
            const char *s = (const char *)(p + 8);
            int i = 0;
            while (s[i] && i < (int)sizeof(g_cmdline) - 1) {
                g_cmdline[i] = s[i];
                i++;
            }
            g_cmdline[i] = 0;
            g_have_cmdline = 1;
        }
        /* tags aligned to 8 bytes */
        size = (size + 7u) & ~7u;
        if (size < 8) break;
        p += size;
    }
}

const char *mb2_cmdline(void) {
    return g_have_cmdline ? g_cmdline : "";
}

/* Return 'A'/'B' if cios.slot=X present, else 0 */
static int match_kv(const char *s, const char *key) {
    for (; *key; key++, s++)
        if (*s != *key) return 0;
    return *s == '=';
}

char mb2_boot_slot(void) {
    const char *s = mb2_cmdline();
    while (*s) {
        if (match_kv(s, "cios.slot") || match_kv(s, "aios.slot")) {
            /* skip to value */
            while (*s && *s != '=') s++;
            if (*s == '=') {
                char c = s[1];
                if (c == 'A' || c == 'a') return 'A';
                if (c == 'B' || c == 'b') return 'B';
            }
        }
        s++;
    }
    return 0;
}
