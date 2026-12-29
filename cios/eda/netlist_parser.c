#include <stdint.h>
#include <string.h>

typedef struct {
    char name[16];
    char type[8];
    char pins[4][16];
    int pin_count;
} NetlistNode;

typedef struct {
    NetlistNode nodes[64];
    int node_count;
} Netlist;

int parse_netlist(const char *input, Netlist *out) {
    if (!input || !out) return -1;
    out->node_count = 0;
    const char *p = input;
    while (*p) {
        while (*p == ' ' || *p == '\n') p++;
        if (!*p) break;
        NetlistNode *n = &out->nodes[out->node_count];
        n->pin_count = 0;
        n->name[0] = '\0';
        n->type[0] = '\0';
        int i = 0;
        while (*p && *p != ' ' && *p != '\n' && i < 15) n->name[i++] = *p++;
        n->name[i] = '\0';
        while (*p == ' ') p++;
        i = 0;
        while (*p && *p != ' ' && *p != '\n' && i < 7) n->type[i++] = *p++;
        n->type[i] = '\0';
        while (*p == ' ') p++;
        while (*p && *p != '\n') {
            if (n->pin_count >= 4) break;
            i = 0;
            while (*p && *p != ' ' && *p != '\n' && i < 15) n->pins[n->pin_count][i++] = *p++;
            n->pins[n->pin_count][i] = '\0';
            n->pin_count++;
            while (*p == ' ') p++;
        }
        if (*p == '\n') p++;
        out->node_count++;
        if (out->node_count >= 64) break;
    }
    return 0;
}
