typedef struct {
    int64_t value;
    int8_t scale;
} fixed_decimal;

fixed_decimal fd_add(fixed_decimal a, fixed_decimal b) {
    if (a.scale > b.scale) {
        int64_t adj = b.value;
        for (int i = b.scale; i < a.scale; i++) adj *= 10;
        return (fixed_decimal){a.value + adj, a.scale};
    }
    int64_t adj = a.value;
    for (int i = a.scale; i < b.scale; i++) adj *= 10;
    return (fixed_decimal){adj + b.value, b.scale};
}
