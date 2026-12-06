/* SPDX-License-Identifier: MIT
 * Contract Indentation Formatter Rule
 *
 * This module provides a simple formatter that enforces a consistent
 * indentation style for Solidity contracts. It is intended for use in
 * the AI Lang tooling chain on paper/testnet environments only.
 *
 * The rule assumes 4 spaces per indentation level and aligns opening
 * braces on the same line as the contract or function declaration.
 *
 * Usage:
 *   char *formatted = format_contract_indentation(source);
 *   // Remember to free(formatted) when done.
 */

#include <stddef.h>
#include <stdlib.h>
#include <string.h>

/* Helper to count leading spaces */
static size_t count_leading_spaces(const char *line)
{
    size_t count = 0;
    while (*line == ' ') {
        ++count;
        ++line;
    }
    return count;
}

/* Simple indentation formatter for Solidity source code */
char *format_contract_indentation(const char *source)
{
    if (!source) return NULL;

    /* Estimate output size (worst case same as input) */
    size_t len = strlen(source);
    char *out = malloc(len + 1);
    if (!out) return NULL;

    const char *src = source;
    char *dst = out;
    int indent_level = 0;

    while (*src) {
        /* Skip leading whitespace */
        while (*src == ' ' || *src == '\t') ++src;

        /* Adjust indent based on braces */
        if (*src == '}') indent_level = (indent_level > 0) ? indent_level - 1 : 0;

        /* Write indentation */
        for (int i = 0; i < indent_level; ++i) {
            *dst++ = ' '; *dst++ = ' '; *dst++ = ' '; *dst++ = ' ';
        }

        /* Copy line until newline */
        while (*src && *src != '\\n') {
            *dst++ = *src++;
        }
        if (*src == '\\n') {
            *dst++ = *src++; /* copy newline */
        }
\n+        if (*src == '{') indent_level++; /* increase after opening brace */
    }
    *dst = '\\0';
    return out;
}
