#include <stdbool.h>

bool netlist_parse(const char *s);

int main(void) {
    if (!netlist_parse("module t(); endmodule")) return 1;
    if (netlist_parse("")) return 1;
    return 0;
}
