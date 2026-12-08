#ifndef PAPER_KRAKEN_H
#define PAPER_KRAKEN_H

/* Fitness term for strategy robustness across market regimes (paper only) */
double paper_kraken_fitness(const double *regime_returns, size_t n);

#endif /* PAPER_KRAKEN_H */
