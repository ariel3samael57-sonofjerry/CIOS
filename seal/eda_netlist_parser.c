/*
 * Basic EDA netlist parser in SEAL
 *
 * This file contains a simple parser for EDA netlists.
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    char name[256];
    int pin_count;
} Component;

void parse_netlist(const char *filename) {
    FILE *file = fopen(filename, "r");
    if (!file) {
        perror("Failed to open netlist file");
        return;
    }

    Component component;
    while (fscanf(file, "%s %d", component.name, &component.pin_count) == 2) {
        printf("Component: %s, Pin Count: %d\n", component.name, component.pin_count);
    }

    fclose(file);
}

int main(int argc, char *argv[]) {
    if (argc != 2) {
        fprintf(stderr, "Usage: %s <netlist_file>\n", argv[0]);
        return 1;
    }

    parse_netlist(argv[1]);
    return 0;
}
