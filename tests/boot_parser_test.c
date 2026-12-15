#include <assert.h>
#include <string.h>

int boot_parse(const char *cmd, int *argc, char **argv);

int main(void) {
    const char *line = "load 0x1000";
    int argc; char *argv[4];
    assert(boot_parse(line, &argc, argv) == 0);
    assert(argc == 2 && strcmp(argv[0], "load") == 0);
    return 0;
}
