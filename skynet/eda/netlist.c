#include <skynet/eda/netlist.h>
#include <skynet/mem/arena.h>
#include <string.h>
#include <ctype.h>

struct netlist_parser {
    const char *input;
    size_t len;
    size_t pos;
    struct arena *arena;
    struct netlist *netlist;
};

static void skip_whitespace(struct netlist_parser *p) {
    while (p->pos < p->len && isspace((unsigned char)p->input[p->pos])) {
        p->pos++;
    }
}

static void skip_comment(struct netlist_parser *p) {
    if (p->pos < p->len && p->input[p->pos] == '*') {
        while (p->pos < p->len && p->input[p->pos] != '\n') {
            p->pos++;
        }
    }
}

static char *parse_token(struct netlist_parser *p) {
    skip_whitespace(p);
    skip_comment(p);
    skip_whitespace(p);

    if (p->pos >= p->len) return NULL;

    size_t start = p->pos;
    while (p->pos < p->len && !isspace((unsigned char)p->input[p->pos])) {
        p->pos++;
    }

    size_t tok_len = p->pos - start;
    if (tok_len == 0) return NULL;

    char *tok = arena_alloc(p->arena, tok_len + 1);
    if (!tok) return NULL;
    memcpy(tok, p->input + start, tok_len);
    tok[tok_len] = '\0';
    return tok;
}

static double parse_value(const char *str) {
    char *end;
    double val = strtod(str, &end);
    if (end == str) return 0.0;

    double mult = 1.0;
    switch (*end) {
        case 'T': mult = 1e12; break;
        case 'G': mult = 1e9; break;
        case 'M': mult = 1e6; break;
        case 'k': mult = 1e3; break;
        case 'm': mult = 1e-3; break;
        case 'u': mult = 1e-6; break;
        case 'n': mult = 1e-9; break;
        case 'p': mult = 1e-12; break;
        case 'f': mult = 1e-15; break;
        default: return val;
    }
    return val * mult;
}

static int add_node(struct netlist *nl, const char *name) {
    for (size_t i = 0; i < nl->node_count; i++) {
        if (strcmp(nl->nodes[i].name, name) == 0) {
            return (int)i;
        }
    }

    if (nl->node_count >= nl->node_cap) {
        size_t new_cap = nl->node_cap ? nl->node_cap * 2 : 16;
        struct netlist_node *new_nodes = arena_realloc(nl->arena, nl->nodes,
            nl->node_cap * sizeof(struct netlist_node),
            new_cap * sizeof(struct netlist_node));
        if (!new_nodes) return -1;
        nl->nodes = new_nodes;
        nl->node_cap = new_cap;
    }

    struct netlist_node *node = &nl->nodes[nl->node_count++];
    node->name = arena_strdup(nl->arena, name);
    node->index = nl->node_count - 1;
    return node->index;
}

static int parse_component(struct netlist_parser *p) {
    char *type_tok = parse_token(p);
    if (!type_tok) return 0;

    char type = toupper((unsigned char)type_tok[0]);
    if (type != 'R' && type != 'C' && type != 'L' && type != 'V' &&
        type != 'I' && type != 'D' && type != 'Q' && type != 'M' &&
        type != 'E' && type != 'G' && type != 'H' && type != 'F') {
        return -1;
    }

    char *name = arena_strdup(p->arena, type_tok);
    if (!name) return -1;

    char *node1_name = parse_token(p);
    char *node2_name = parse_token(p);
    if (!node1_name || !node2_name) return -1;

    int node1 = add_node(p->netlist, node1_name);
    int node2 = add_node(p->netlist, node2_name);
    if (node1 < 0 || node2 < 0) return -1;

    double value = 0.0;
    char *val_tok = parse_token(p);
    if (val_tok) {
        value = parse_value(val_tok);
    }

    if (p->netlist->comp_count >= p->netlist->comp_cap) {
        size_t new_cap = p->netlist->comp_cap ? p->netlist->comp_cap * 2 : 16;
        struct netlist_comp *new_comps = arena_realloc(p->netlist->arena,
            p->netlist->comps, p->netlist->comp_cap * sizeof(struct netlist_comp),
            new_cap * sizeof(struct netlist_comp));
        if (!new_comps) return -1;
        p->netlist->comps = new_comps;
        p->netlist->comp_cap = new_cap;
    }

    struct netlist_comp *comp = &p->netlist->comps[p->netlist->comp_count++];
    comp->name = name;
    comp->type = type;
    comp->nodes[0] = node1;
    comp->nodes[1] = node2;
    comp->value = value;
    comp->extra = NULL;

    return 1;
}

struct netlist *netlist_parse(struct arena *arena, const char *input, size_t len) {
    if (!arena || !input) return NULL;

    struct netlist *nl = arena_alloc(arena, sizeof(struct netlist));
    if (!nl) return NULL;

    nl->arena = arena;
    nl->nodes = NULL;
    nl->node_count = 0;
    nl->node_cap = 0;
    nl->comps = NULL;
    nl->comp_count = 0;
    nl->comp_cap = 0;
    nl->title = NULL;

    struct netlist_parser p = {
        .input = input,
        .len = len,
        .pos = 0,
        .arena = arena,
        .netlist = nl
    };

    char *first_tok = parse_token(&p);
    if (first_tok) {
        nl->title = arena_strdup(arena, first_tok);
    }

    while (p.pos < p.len) {
        int r = parse_component(&p);
        if (r < 0) {
            return NULL;
        }
        if (r == 0) break;
    }

    return nl;
}

void netlist_free(struct netlist *nl) {
    (void)nl;
}

const struct netlist_node *netlist_get_node(const struct netlist *nl, size_t idx) {
    if (idx >= nl->node_count) return NULL;
    return &nl->nodes[idx];
}

const struct netlist_comp *netlist_get_comp(const struct netlist *nl, size_t idx) {
    if (idx >= nl->comp_count) return NULL;
    return &nl->comps[idx];
}

size_t netlist_node_count(const struct netlist *nl) {
    return nl->node_count;
}

size_t netlist_comp_count(const struct netlist *nl) {
    return nl->comp_count;
}
