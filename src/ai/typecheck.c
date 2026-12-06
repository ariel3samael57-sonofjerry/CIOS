#include <stddef.h>

typedef enum { T_INT, T_STR, T_UNKNOWN } ai_type;

ai_type ai_infer_type(const char *expr) {
    if (!expr) return T_UNKNOWN;
    if (expr[0] >= '0' && expr[0] <= '9') return T_INT;
    if (expr[0] == '"') return T_STR;
    return T_UNKNOWN;
}
