#include <stddef.h>
#include <stdint.h>
#include <stdbool.h>
#include <ctype.h>
#include "../../ast.h"
#include "../../diagnostic.h"
#include "../../token.h"

static bool is_valid_numeric_literal(const char *start, size_t len)
{
    if (len == 0)
        return false;

    size_t i = 0;
    bool has_digit = false;
    bool has_dot = false;
    bool has_exp = false;
    bool exp_has_digit = false;

    if (start[i] == '0' && len > 1) {
        char c = start[i + 1];
        if (c == 'x' || c == 'X') {
            i += 2;
            for (; i < len; i++) {
                if (!isxdigit((unsigned char)start[i]))
                    return false;
                has_digit = true;
            }
            return has_digit;
        }
        if (c == 'b' || c == 'B') {
            i += 2;
            for (; i < len; i++) {
                if (start[i] != '0' && start[i] != '1')
                    return false;
                has_digit = true;
            }
            return has_digit;
        }
        if (c == 'o' || c == 'O') {
            i += 2;
            for (; i < len; i++) {
                if (start[i] < '0' || start[i] > '7')
                    return false;
                has_digit = true;
            }
            return has_digit;
        }
    }

    for (; i < len; i++) {
        char c = start[i];
        if (isdigit((unsigned char)c)) {
            has_digit = true;
            if (has_exp)
                exp_has_digit = true;
        } else if (c == '_') {
            continue;
        } else if (c == '.' && !has_dot && !has_exp) {
            has_dot = true;
        } else if ((c == 'e' || c == 'E') && !has_exp && has_digit) {
            has_exp = true;
            if (i + 1 < len && (start[i + 1] == '+' || start[i + 1] == '-'))
                i++;
        } else {
            return false;
        }
    }

    if (has_exp && !exp_has_digit)
        return false;

    return has_digit;
}

void lint_rule_numeric_literal(const ast_node_t *node, diagnostic_list_t *diags)
{
    if (!node || node->kind != AST_NUMERIC_LITERAL)
        return;

    const token_t *tok = node->token;
    if (!tok)
        return;

    if (!is_valid_numeric_literal(tok->text, tok->length)) {
        diagnostic_report(diags, DIAG_WARNING, tok->location,
            "invalid numeric literal format");
    }
}

