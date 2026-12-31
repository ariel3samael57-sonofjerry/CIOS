#include <stdint.h>

typedef struct {
    const char *name;
    uint32_t width;
    uint32_t type;
} hdl_net_t;

typedef struct {
    const char *module_name;
    hdl_net_t *ports;
    uint32_t port_count;
} hdl_module_t;

int hdl_emit_netlist(const hdl_module_t *mod, char *buf, uint32_t buf_size) {
    if (!mod || !buf || buf_size == 0) return -1;
    uint32_t pos = 0;
    pos += (uint32_t)__builtin_snprintf(buf + pos, buf_size - pos, "module %s(", mod->module_name);
    for (uint32_t i = 0; i < mod->port_count; i++) {
        if (i > 0) pos += (uint32_t)__builtin_snprintf(buf + pos, buf_size - pos, ", ");
        pos += (uint32_t)__builtin_snprintf(buf + pos, buf_size - pos, "%s %s", mod->ports[i].name, mod->ports[i].width > 1 ? "wire" : "input");
    }
    pos += (uint32_t)__builtin_snprintf(buf + pos, buf_size - pos, ");\nendmodule\n");
    return (int)pos;
}
