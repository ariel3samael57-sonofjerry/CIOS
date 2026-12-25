#include <stdio.h>
#include <string.h>

typedef struct {
    double price;
    double qty;
    int side; /* 0=buy, 1=sell */
} Trade;

int export_trades_csv(const Trade *trades, int count, FILE *out) {
    if (!trades || count < 0 || !out) return -1;

    if (fprintf(out, "price,qty,side\n") < 0) return -1;

    for (int i = 0; i < count; i++) {
        const char *side_str = (trades[i].side == 0) ? "buy" : "sell";
        if (fprintf(out, "%.8f,%.8f,%s\n",
                    trades[i].price,
                    trades[i].qty,
                    side_str) < 0) {
            return -1;
        }
    }

    if (fflush(out) != 0) return -1;
    return 0;
}

#ifdef CIOS_TEST
#include <assert.h>

int main(void) {
    Trade trades[] = {
        {100.5, 1.2, 0},
        {101.0, 1.2, 1}
    };

    FILE *f = fopen("test_out.csv", "w");
    assert(f != NULL);
    assert(export_trades_csv(trades, 2, f) == 0);
    fclose(f);

    f = fopen("test_out.csv", "r");
    assert(f != NULL);
    char buf[256];
    assert(fgets(buf, sizeof(buf), f) != NULL);
    assert(strcmp(buf, "price,qty,side\n") == 0);
    fclose(f);
    return 0;
}
#endif
