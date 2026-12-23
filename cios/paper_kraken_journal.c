#include <stdio.h>
#include <string.h>

typedef struct {
    long long ts;
    double price;
    double qty;
    char side[4];
} Trade;

int export_journal_csv(const Trade *trades, int count, FILE *out) {
    if (!trades || count < 0 || !out) return -1;
    if (fprintf(out, "timestamp,price,quantity,side\n") < 0) return -1;
    for (int i = 0; i < count; i++) {
        if (fprintf(out, "%lld,%.8f,%.8f,%s\n",
                    trades[i].ts,
                    trades[i].price,
                    trades[i].qty,
                    trades[i].side) < 0) {
            return -1;
        }
    }
    return 0;
}

#ifdef CIOS_TEST
#include <assert.h>
int main(void) {
    Trade t[2] = {
        {1700000000, 100.5, 1.2, "buy"},
        {1700000001, 101.0, 0.8, "sell"}
    };
    FILE *f = tmpfile();
    assert(f);
    assert(export_journal_csv(t, 2, f) == 0);
    rewind(f);
    char buf[256];
    assert(fgets(buf, sizeof buf, f) && strcmp(buf, "timestamp,price,quantity,side\n") == 0);
    assert(fgets(buf, sizeof buf, f) && strcmp(buf, "1700000000,100.50000000,1.20000000,buy\n") == 0);
    assert(fgets(buf, sizeof buf, f) && strcmp(buf, "1700000001,101.00000000,0.80000000,sell\n") == 0);
    fclose(f);
    return 0;
}
#endif
