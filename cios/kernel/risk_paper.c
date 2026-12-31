#include <stdint.h>
#include <stdbool.h>

typedef struct {
    int64_t max_consecutive_losses;
    int64_t current_consecutive_losses;
    bool halted;
} PaperRiskState;

void paper_risk_init(PaperRiskState *s, int64_t max_losses) {
    s->max_consecutive_losses = max_losses;
    s->current_consecutive_losses = 0;
    s->halted = false;
}

bool paper_risk_on_trade_result(PaperRiskState *s, bool is_loss) {
    if (s->halted) {
        return false;
    }

    if (is_loss) {
        s->current_consecutive_losses++;
        if (s->current_consecutive_losses >= s->max_consecutive_losses) {
            s->halted = true;
            return false;
        }
    } else {
        s->current_consecutive_losses = 0;
    }

    return true;
}

bool paper_risk_is_halted(const PaperRiskState *s) {
    return s->halted;
}

void paper_risk_reset(PaperRiskState *s) {
    s->current_consecutive_losses = 0;
    s->halted = false;
}
