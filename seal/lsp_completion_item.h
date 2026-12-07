/* SPDX-License-Identifier: MIT */
#ifndef SEAL_LSP_COMPLETION_ITEM_H
#define SEAL_LSP_COMPLETION_ITEM_H

typedef struct {
    const char *label;
    int kind;
    const char *detail;
} seal_lsp_completion_item;

seal_lsp_completion_item seal_lsp_make_completion(const char *label);

#endif /* SEAL_LSP_COMPLETION_ITEM_H */
