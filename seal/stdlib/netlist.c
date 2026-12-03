#include <stddef.h>
#include <stdint.h>

typedef struct {
    const char *name;
    const char **pins;
    size_t pin_count;
} seal_netlist_cell_t;

typedef struct {
    seal_netlist_cell_t *cells;
    size_t cell_count;
    size_t cell_cap;
} seal_netlist_t;

int seal_netlist_init(seal_netlist_t *nl) {
    if (!nl) return -1;
    nl->cells = 0;
    nl->cell_count = 0;
    nl->cell_cap = 0;
    return 0;
}

int seal_netlist_add_cell(seal_netlist_t *nl, const char *name, const char **pins, size_t pin_count) {
    if (!nl || !name || !pins) return -1;
    if (nl->cell_count == nl->cell_cap) {
        size_t new_cap = nl->cell_cap ? nl->cell_cap * 2 : 8;
        seal_netlist_cell_t *tmp = (seal_netlist_cell_t*)0;
        /* Freestanding: caller must provide allocation or use static buffer.
           For stdlib helper, we assume nl->cells is pre-allocated or we return -2 if full. */
        if (!nl->cells) return -2; 
        /* In a real freestanding env without malloc, this would require a pool. 
           Here we assume the struct is backed by a static array or similar. */
        /* Since we cannot malloc in freestanding C11 without a custom allocator, 
           this helper is typically used with a pre-allocated array. */
        /* For the purpose of this patch, we assume the user manages the array growth 
           or we simply return -2 if the current capacity is insufficient and no realloc is available. */
        return -2;
    }
    nl->cells[nl->cell_count].name = name;
    nl->cells[nl->cell_count].pins = pins;
    nl->cells[nl->cell_count].pin_count = pin_count;
    nl->cell_count++;
    return 0;
}
