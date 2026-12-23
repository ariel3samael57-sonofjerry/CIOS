/* SPDX-License-Identifier: MIT */
/* Solidity formatter stub - freestanding C11 */

#include <stddef.h>
#include <stdint.h>

/* Forward declaration for AST node (opaque to formatter) */
struct sol_ast_node;

/* Format options */
struct sol_fmt_opts {
    uint32_t indent_spaces;
    uint32_t max_line_len;
};

/* Format a Solidity AST into a pre-allocated buffer.
 * Returns bytes written, or (size_t)-1 on error. */
size_t sol_fmt(const struct sol_ast_node *root,
               char *buf, size_t bufsz,
               const struct sol_fmt_opts *opts)
{
    (void)root;
    (void)buf;
    (void)bufsz;
    (void)opts;
    return (size_t)-1;
}

/* Default options initializer */
static inline struct sol_fmt_opts sol_fmt_default_opts(void)
{
    return (struct sol_fmt_opts){ .indent_spaces = 4, .max_line_len = 120 };
}
