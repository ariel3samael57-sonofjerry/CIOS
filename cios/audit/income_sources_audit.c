#include <stdint.h>
#include <stddef.h>
#include <stdio.h>

typedef enum {
    SRC_PROXYRACK,
    SRC_EARNFM,
    SRC_MYST_AIOZ,
    SRC_FOREX_PAPER,
    SRC_LP_PAPER,
    SRC_COUNT
} SourceId;

typedef struct {
    SourceId id;
    const char *name;
    const char *source;
    double balance;
    double rate;
    const char *period;
    const char *verified_date;
    int stale;
    int terminated;
} IncomeSource;

static const IncomeSource sources[5] = {
    {
        .id = SRC_PROXYRACK,
        .name = "Proxyrack",
        .source = "proxyrack_api",
        .balance = 0.0,
        .rate = 0.0,
        .period = "monthly",
        .verified_date = "2026-12-26",
        .stale = 0,
        .terminated = 0
    },
    {
        .id = SRC_EARNFM,
        .name = "EarnFM",
        .source = "earnfm_api",
        .balance = 0.0,
        .rate = 0.0,
        .period = "monthly",
        .verified_date = "2026-12-26",
        .stale = 0,
        .terminated = 0
    },
    {
        .id = SRC_MYST_AIOZ,
        .name = "Myst/AIOZ/Gridcoin",
        .source = "gridcoin_final",
        .balance = 0.0,
        .rate = 0.0,
        .period = "final",
        .verified_date = "2026-12-26",
        .stale = 0,
        .terminated = 1
    },
    {
        .id = SRC_FOREX_PAPER,
        .name = "Forex Paper",
        .source = "forex_paper",
        .balance = 0.0,
        .rate = 0.0,
        .period = "daily",
        .verified_date = "2026-12-26",
        .stale = 0,
        .terminated = 0
    },
    {
        .id = SRC_LP_PAPER,
        .name = "LP Paper",
        .source = "lp_paper",
        .balance = 0.0,
        .rate = 0.0,
        .period = "daily",
        .verified_date = "2026-12-26",
        .stale = 0,
        .terminated = 0
    }
};

static int is_stale(const char *verified_date) {
    if (verified_date == NULL) return 1;
    if (verified_date[0] == '\0') return 1;
    return 0;
}

static double compute_total_balance(void) {
    double total = 0.0;
    for (size_t i = 0; i < SRC_COUNT; i++) {
        total += sources[i].balance;
    }
    return total;
}

static int audit_sources(void) {
    int errors = 0;
    for (size_t i = 0; i < SRC_COUNT; i++) {
        const IncomeSource *src = &sources[i];
        
        if (src->name == NULL || src->source == NULL) {
            errors++;
            continue;
        }
        
        if (is_stale(src->verified_date)) {
            src->stale = 1;
        }
        
        if (src->terminated && src->balance != 0.0) {
            errors++;
        }
    }
    return errors;
}

void print_audit_report(void) {
    printf("CIOS Income Source Audit #15702\n");
    printf("================================\n");
    printf("%-20s %-20s %12s %10s %-10s %-12s %-6s %-10s\n",
           "Source", "Origin", "Balance", "Rate", "Period", "Verified", "Stale", "Status");
    printf("--------------------------------------------------------------------------------------------\n");
    
    double total = 0.0;
    for (size_t i = 0; i < SRC_COUNT; i++) {
        const IncomeSource *src = &sources[i];
        const char *status = src->terminated ? "FINAL" : "ACTIVE";
        printf("%-20s %-20s %12.4f %10.4f %-10s %-12s %-6d %-10s\n",
               src->name,
               src->source,
               src->balance,
               src->rate,
               src->period,
               src->verified_date,
               src->stale,
               status);
        total += src->balance;
    }
    
    printf("--------------------------------------------------------------------------------------------\n");
    printf("Total Balance: %.4f\n", total);
    printf("Sources Audited: %d\n", SRC_COUNT);
    printf("Stale Sources: ");
    int stale_count = 0;
    for (size_t i = 0; i < SRC_COUNT; i++) {
        if (sources[i].stale) stale_count++;
    }
    printf("%d\n", stale_count);
    printf("Terminated Sources: ");
    int term_count = 0;
    for (size_t i = 0; i < SRC_COUNT; i++) {
        if (sources[i].terminated) term_count++;
    }
    printf("%d\n", term_count);
}

int main(void) {
    int errors = audit_sources();
    print_audit_report();
    if (errors > 0) {
        printf("Audit failed with %d errors\n", errors);
        return 1;
    }
    printf("Audit passed\n");
    return 0;
}
