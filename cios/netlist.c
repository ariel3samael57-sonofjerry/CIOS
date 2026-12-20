#include <stdint.h>
#include <string.h>

typedef struct {
    char name[16];
    char type[8];
    char pins[8][16];
    int pin_count;
} NetlistNode;

typedef struct {
    NetlistNode nodes[64];
    int node_count;
} Netlist;

int netlist_parse(Netlist *nl, const char *text) {
    if (!nl || !text) return -1;
    nl->node_count = 0;
    const char *p = text;
    while (*p && nl->node_count < 64) {
        while (*p == ' ' || *p == '\n' || *p == '\r') p++;
        if (!*p) break;
        NetlistNode *n = &nl->nodes[nl->node_count];
        n->pin_count = 0;
        memset(n, 0, sizeof(NetlistNode));
        int i = 0;
        while (*p && *p != ' ' && *p != '\n' && *p != '\r' && i < 15) n->name[i++] = *p++;
        n->name[i] = 0;
        while (*p == ' ') p++;
        i = 0;
        while (*p && *p != ' ' && *p != '\n' && *p != '\r' && i < 7) n->type[i++] = *p++;
        n->type[i] = 0;
        while (*p == ' ') p++;
        while (*p && *p != '\n' && *p != '\r' && n->pin_count < 8) {
            i = 0;
            while (*p && *p != ' ' && *p != '\n' && *p != '\r' && i < 15) n->pins[n->pin_count][i++] = *p++;
            n->pins[n->pin_count][i] = 0;
            n->pin_count++;
            while (*p == ' ') p++;
        }
        while (*p && *p != '\n' && *p != '\r') p++;
        if (*p == '\n' || *p == '\r') p++;
        nl->node_count++;
    }
    return nl->node_count;
}
