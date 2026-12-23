#include <stdio.h>
#include <string.h>
#include <time.h>
#include <stdlib.h>

typedef struct {
    char pair[16];
    double total_volume;
    double realized_pnl;
    double fees_paid;
    int trade_count;
} PairStats;

typedef struct {
    char month[7];
    PairStats pairs[10];
    int pair_count;
    double total_pnl;
    double total_fees;
    int total_trades;
} MonthlySummary;

static void reset_pair_stats(PairStats *ps) {
    ps->total_volume = 0.0;
    ps->realized_pnl = 0.0;
    ps->fees_paid = 0.0;
    ps->trade_count = 0;
}

static void reset_monthly_summary(MonthlySummary *ms) {
    ms->pair_count = 0;
    ms->total_pnl = 0.0;
    ms->total_fees = 0.0;
    ms->total_trades = 0;
    for (int i = 0; i < 10; i++) {
        reset_pair_stats(&ms->pairs[i]);
    }
}

static int find_or_create_pair(MonthlySummary *ms, const char *pair) {
    for (int i = 0; i < ms->pair_count; i++) {
        if (strcmp(ms->pairs[i].pair, pair) == 0) {
            return i;
        }
    }
    if (ms->pair_count >= 10) {
        return -1;
    }
    int idx = ms->pair_count++;
    strncpy(ms->pairs[idx].pair, pair, 15);
    ms->pairs[idx].pair[15] = '\0';
    reset_pair_stats(&ms->pairs[idx]);
    return idx;
}

int generate_monthly_summary_csv(const char *input_csv, const char *output_csv) {
    FILE *in = fopen(input_csv, "r");
    if (!in) return -1;

    FILE *out = fopen(output_csv, "w");
    if (!out) {
        fclose(in);
        return -1;
    }

    fprintf(out, "month,pair,total_volume,realized_pnl,fees_paid,trade_count\n");

    char line[256];
    MonthlySummary current_month = {0};
    char current_month_str[7] = "";

    while (fgets(line, sizeof(line), in)) {
        if (line[0] == '\n' || line[0] == '\r') continue;
        if (strncmp(line, "timestamp", 9) == 0) continue;

        char *ts = strtok(line, ",");
        char *pair = strtok(NULL, ",");
        char *volume = strtok(NULL, ",");
        char *pnl = strtok(NULL, ",");
        char *fees = strtok(NULL, ",");

        if (!ts || !pair || !volume || !pnl || !fees) continue;

        time_t t = (time_t)atoll(ts);
        struct tm *tm_info = gmtime(&t);
        if (!tm_info) continue;

        char month_str[7];
        strftime(month_str, sizeof(month_str), "%Y-%m", tm_info);

        if (strcmp(month_str, current_month_str) != 0) {
            if (current_month_str[0] != '\0') {
                for (int i = 0; i < current_month.pair_count; i++) {
                    fprintf(out, "%s,%s,%.8f,%.8f,%.8f,%d\n",
                            current_month.month,
                            current_month.pairs[i].pair,
                            current_month.pairs[i].total_volume,
                            current_month.pairs[i].realized_pnl,
                            current_month.pairs[i].fees_paid,
                            current_month.pairs[i].trade_count);
                }
            }
            reset_monthly_summary(&current_month);
            strncpy(current_month.month, month_str, 6);
            current_month.month[6] = '\0';
            strncpy(current_month_str, month_str, 6);
            current_month_str[6] = '\0';
        }

        int idx = find_or_create_pair(&current_month, pair);
        if (idx < 0) continue;

        double vol = atof(volume);
        double p = atof(pnl);
        double f = atof(fees);

        current_month.pairs[idx].total_volume += vol;
        current_month.pairs[idx].realized_pnl += p;
        current_month.pairs[idx].fees_paid += f;
        current_month.pairs[idx].trade_count++;

        current_month.total_pnl += p;
        current_month.total_fees += f;
        current_month.total_trades++;
    }

    if (current_month_str[0] != '\0') {
        for (int i = 0; i < current_month.pair_count; i++) {
            fprintf(out, "%s,%s,%.8f,%.8f,%.8f,%d\n",
                    current_month.month,
                    current_month.pairs[i].pair,
                    current_month.pairs[i].total_volume,
                    current_month.pairs[i].realized_pnl,
                    current_month.pairs[i].fees_paid,
                    current_month.pairs[i].trade_count);
        }
    }

    fclose(in);
    fclose(out);
    return 0;
}

int main(int argc, char *argv[]) {
    if (argc != 3) {
        fprintf(stderr, "Usage: %s <input.csv> <output.csv>\n", argv[0]);
        return 1;
    }
    return generate_monthly_summary_csv(argv[1], argv[2]);
}
