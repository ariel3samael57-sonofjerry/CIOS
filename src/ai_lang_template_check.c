/* SPDX-License-Identifier: MIT */
/* AI language contract template syntax checker */

/* Returns 0 if the template contains at least one "{{" and one "}}" pair,
 * otherwise returns -1. Designed for freestanding C11 environments. */
int check_ai_lang_template(const char *src)
{
    if (!src)
        return -1;

    int has_open = 0;
    int has_close = 0;

    for (const char *p = src; *p != '\0'; ++p) {
        if (p[0] == '{' && p[1] == '{')
            has_open = 1;
        if (p[0] == '}' && p[1] == '}')
            has_close = 1;
        if (has_open && has_close)
            break;
    }

    return (has_open && has_close) ? 0 : -1;
}
