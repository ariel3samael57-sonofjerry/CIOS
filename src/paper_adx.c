#include "paper.h"

int paper_evolve_adx_refine(int adx, int paper_only) {
    if (!paper_only) return 0;
    return adx >= 25;
}
