#include <stdio.h>
#include <string.h>
#include <math.h>

typedef struct {
    double total_return;
    double sharpe_ratio;
    double max_drawdown;
    double win_rate;
    int trades;
} BacktestMetrics;

static const char *LATEX_TEMPLATE = 
"\\documentclass{article}\n"
"\\usepackage{booktabs}\n"
"\\usepackage{siunitx}\n"
"\\begin{document}\n"
"\\section*{Backtest Report (Paper Only)}\n"
"\\begin{table}[h]\n"
"\\centering\n"
"\\begin{tabular}{lr}\n"
"\\toprule\n"
"Metric & Value \\\\\n"
"\\midrule\n"
"Total Return & \\SI{%s}{\\percent} \\\\\n"
"Sharpe Ratio & \\SI{%s}{} \\\\\n"
"Max Drawdown & \\SI{%s}{\\percent} \\\\\n"
"Win Rate & \\SI{%s}{\\percent} \\\\\n"
"Trades & %d \\\\\n"
"\\bottomrule\n"
"\\end{tabular}\n"
"\\end{table}\n"
"\\end{document}\n";

int generate_backtest_report(const BacktestMetrics *metrics, const char *output_path) {
    if (!metrics || !output_path) {
        return -1;
    }

    FILE *fp = fopen(output_path, "w");
    if (!fp) {
        return -1;
    }

    char buffer[1024];
    int len = snprintf(buffer, sizeof(buffer), LATEX_TEMPLATE,
                       metrics->total_return,
                       metrics->sharpe_ratio,
                       metrics->max_drawdown,
                       metrics->win_rate,
                       metrics->trades);

    if (len < 0 || (size_t)len >= sizeof(buffer)) {
        fclose(fp);
        return -1;
    }

    size_t written = fwrite(buffer, 1, len, fp);
    if (written != (size_t)len) {
        fclose(fp);
        return -1;
    }

    if (fclose(fp) != 0) {
        return -1;
    }

    return 0;
}

int main(void) {
    BacktestMetrics m = {
        .total_return = 12.5,
        .sharpe_ratio = 1.8,
        .max_drawdown = -5.2,
        .win_rate = 60.0,
        .trades = 150
    };

    if (generate_backtest_report(&m, "backtest_report.tex") != 0) {
        return 1;
    }

    return 0;
}
