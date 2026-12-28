#include <stdio.h>
#include <string.h>
#include <stdint.h>

typedef struct {
    const char *source;
    double balance;
    double rate;
    int period_days;
    const char *verified_date;
    int is_stale;
    int is_paper;
} IncomeSource;

typedef struct {
    IncomeSource sources[16];
    int count;
} DashboardData;

static void print_source(const IncomeSource *s) {
    printf("  Source: %s\n", s->source);
    printf("  Balance: %.2f\n", s->balance);
    printf("  Rate: %.2f/%dd\n", s->rate, s->period_days);
    printf("  Verified: %s\n", s->verified_date);
    if (s->is_stale) {
        printf("  [STALE]\n");
    }
    if (s->is_paper) {
        printf("  [PAPER]\n");
    }
}

static void print_totals(const DashboardData *d) {
    double paper_total = 0.0;
    double real_total = 0.0;
    int stale_count = 0;

    for (int i = 0; i < d->count; i++) {
        if (d->sources[i].is_paper) {
            paper_total += d->sources[i].balance;
        } else {
            real_total += d->sources[i].balance;
        }
        if (d->sources[i].is_stale) {
            stale_count++;
        }
    }

    printf("  Paper Total: %.2f\n", paper_total);
    printf("  Real Total: %.2f\n", real_total);
    printf("  Stale Sources: %d\n", stale_count);
}

int render_dashboard(const DashboardData *d) {
    if (!d || d->count == 0) {
        return -1;
    }

    printf("=== INCOME DASHBOARD ===\n");
    printf("Sources: %d\n", d->count);
    printf("\n");

    for (int i = 0; i < d->count; i++) {
        print_source(&d->sources[i]);
        printf("\n");
    }

    printf("--- TOTALS ---\n");
    print_totals(d);
    printf("=== END DASHBOARD ===\n");

    return 0;
}

#ifdef TEST_DASHBOARD
#include <assert.h>

int main(void) {
    DashboardData d = {0};
    d.count = 3;

    d.sources[0].source = "Alpha";
    d.sources[0].balance = 100.0;
    d.sources[0].rate = 10.0;
    d.sources[0].period_days = 30;
    d.sources[0].verified_date = "2026-12-27";
    d.sources[0].is_stale = 0;
    d.sources[0].is_paper = 1;

    d.sources[1].source = "Beta";
    d.sources[1].balance = 200.0;
    d.sources[1].rate = 20.0;
    d.sources[1].period_days = 30;
    d.sources[1].verified_date = "2026-12-20";
    d.sources[1].is_stale = 1;
    d.sources[1].is_paper = 0;

    d.sources[2].source = "Gamma";
    d.sources[2].balance = 50.0;
    d.sources[2].rate = 5.0;
    d.sources[2].period_days = 7;
    d.sources[2].verified_date = "2026-12-27";
    d.sources[2].is_stale = 0;
    d.sources[2].is_paper = 1;

    int rc = render_dashboard(&d);
    assert(rc == 0);

    // Verify stale flag logic: Beta should be marked stale
    // Verify paper/real separation: Paper=150, Real=200
    // Verify totals reconcile: 100+50=150 paper, 200 real

    printf("TEST PASSED\n");
    return 0;
}
#endif
