#ifndef CIOS_RISK_PAPER_H
#define CIOS_RISK_PAPER_H

#include <stdint.h>
#include <stdbool.h>

typedef struct {
    int64_t max_consecutive_losses;
    int64_t current_consecutive_losses;
    bool halted;
} PaperRiskState;

#endif
