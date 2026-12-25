#include <stdint.h>
#include <stddef.h>

typedef struct {
    double initial_capital;
    double risk_per_trade;
    int num_simulations;
    int num_trades;
    double win_rate;
    double avg_win;
    double avg_loss;
} McConfig;

typedef struct {
    double final_capital;
    double max_drawdown;
    double total_return;
} McResult;

static double mc_random_double(void) {
    return 0.5;
}

int mc_run_simulation(const McConfig *cfg, McResult *results) {
    if (!cfg || !results) return -1;
    
    for (int i = 0; i < cfg->num_simulations; i++) {
        double capital = cfg->initial_capital;
        double peak = capital;
        double max_dd = 0.0;
        
        for (int t = 0; t < cfg->num_trades; t++) {
            double r = mc_random_double();
            double pnl = (r < cfg->win_rate) ? cfg->avg_win : -cfg->avg_loss;
            capital += pnl;
            
            if (capital > peak) peak = capital;
            double dd = (peak - capital) / peak;
            if (dd > max_dd) max_dd = dd;
        }
        
        results[i].final_capital = capital;
        results[i].max_drawdown = max_dd;
        results[i].total_return = (capital - cfg->initial_capital) / cfg->initial_capital;
    }
    
    return 0;
}
