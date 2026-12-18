/* SPDX-License-Identifier: MIT */
#include <skynet/lsp/hover.h>
#include <skynet/lsp/protocol.h>
#include <skynet/mem/arena.h>
#include <skynet/text/position.h>

struct lsp_hover_provider {
    struct arena *arena;
    const struct lsp_document *doc;
};

static bool
hover_in_range(const struct lsp_range *range, const struct lsp_position *pos)
{
    if (pos->line < range->start.line || pos->line > range->end.line)
        return false;
    if (pos->line == range->start.line && pos->character < range->start.character)
        return false;
    if (pos->line == range->end.line && pos->character > range->end.character)
        return false;
    return true;
}

static const struct lsp_hover_info *
find_hover_at(const struct lsp_document *doc, const struct lsp_position *pos)
{
    for (size_t i = 0; i < doc->hover_count; i++) {
        if (hover_in_range(&doc->hovers[i].range, pos))
            return &doc->hovers[i];
    }
    return NULL;
}

struct lsp_hover_provider *
lsp_hover_provider_create(struct arena *arena, const struct lsp_document *doc)
{
    if (!arena || !doc)
        return NULL;

    struct lsp_hover_provider *hp = arena_alloc(arena, sizeof(*hp));
    if (!hp)
        return NULL;

    hp->arena = arena;
    hp->doc = doc;
    return hp;
}

void
lsp_hover_provider_destroy(struct lsp_hover_provider *hp)
{
    (void)hp;
}

struct lsp_hover_result *
lsp_hover_provider_get(struct lsp_hover_provider *hp,
                       const struct lsp_position *pos)
{
    if (!hp || !pos || !hp->doc)
        return NULL;

    const struct lsp_hover_info *info = find_hover_at(hp->doc, pos);
    if (!info)
        return NULL;

    struct lsp_hover_result *result = arena_alloc(hp->arena, sizeof(*result));
    if (!result)
        return NULL;

    result->contents = info->contents;
    result->range = info->range;
    return result;
}

bool
lsp_hover_provider_register(struct lsp_document *doc,
                            const struct lsp_range *range,
                            const char *contents)
{
    if (!doc || !range || !contents)
        return false;

    if (doc->hover_count >= doc->hover_capacity) {
        size_t new_cap = doc->hover_capacity ? doc->hover_capacity * 2 : 8;
        struct lsp_hover_info *new_hovers = arena_realloc(doc->arena,
            doc->hovers, doc->hover_capacity * sizeof(*doc->hovers),
            new_cap * sizeof(*doc->hovers));
        if (!new_hovers)
            return false;
        doc->hovers = new_hovers;
        doc->hover_capacity = new_cap;
    }

    doc->hovers[doc->hover_count].range = *range;
    doc->hovers[doc->hover_count].contents = contents;
    doc->hover_count++;
    return true;
}
#include <stddef.h>

void skynet_lsp_hover(const char *uri, int line, int col) {
    (void)uri; (void)line; (void)col;
    /* LSP hover stub */
}
/* LSP hover doc support stub for Skynet */
const char *skynet_lsp_hover_doc(const char *symbol) {
    (void)symbol;
    return NULL;
}
#include <stddef.h>

/* minimal LSP hover stub for Skynet keywords */
const char *skynet_lsp_hover(const char *kw) {
    (void)kw;
    return NULL;
}
#include "lsp.h"

void skynet_lsp_hover(const char *uri, uint32_t line, uint32_t col) {
    (void)uri; (void)line; (void)col;
}
