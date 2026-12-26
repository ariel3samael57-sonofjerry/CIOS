/* LSP hover documentation stub for AI language type checker */
/* This file provides a minimal implementation to supply hover text
   for token kinds used by the language server. It is freestanding C11
   and does not depend on any libc facilities. */

/* Forward declaration of token kind enum.
   The actual definition resides in the parser module. */
enum TokenKind;

/* Return a static string describing the token kind for LSP hover.
   The caller must not modify the returned pointer. */
const char *lsp_hover_doc(enum TokenKind kind)
{
    switch (kind) {
        case 0: /* TOKEN_EOF */          return "End of file";
        case 1: /* TOKEN_IDENTIFIER */   return "Identifier";
        case 2: /* TOKEN_INT_LITERAL */  return "Integer literal";
        case 3: /* TOKEN_STRING_LITERAL */ return "String literal";
        case 4: /* TOKEN_BOOL_LITERAL */ return "Boolean literal";
        default:                         return "";
    }
}
/* End of lsp_hover.c */
