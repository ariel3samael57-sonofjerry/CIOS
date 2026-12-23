#ifndef SKYNET_STRUCTURAL_ANALYSIS_H
#define SKYNET_STRUCTURAL_ANALYSIS_H

#include <stddef.h>
#include <stdint.h>

/* Fixed-point scale for freestanding deterministic arithmetic (16.16) */
#define FP_SCALE 65536LL

typedef struct {
    int64_t x;
    int64_t y;
} skynet_point_t;

typedef struct {
    size_t node_a;
    size_t node_b;
    int64_t ea; /* Axial stiffness (E * A) scaled by FP_SCALE */
} skynet_truss_member_t;

/* Calculate simply supported beam maximum bending moment under uniform load w over length L: M = (w * L^2) / 8 */
static inline int64_t skynet_beam_max_moment_udl(int64_t w_scaled, int64_t length_scaled)
{
    if (length_scaled <= 0 || w_scaled < 0) {
        return 0;
    }
    int64_t l2 = (length_scaled * length_scaled) / FP_SCALE;
    return (w_scaled * l2) / (8 * FP_SCALE);
}

/* Calculate simply supported beam midpoint deflection under uniform load: delta = (5 * w * L^4) / (384 * E * I) */
static inline int64_t skynet_beam_mid_deflection(int64_t w, int64_t length, int64_t ei)
{
    if (length <= 0 || w <= 0 || ei <= 0) {
        return 0;
    }
    int64_t l2 = (length * length) / FP_SCALE;
    int64_t l4 = (l2 * l2) / FP_SCALE;
    int64_t num = 5 * ((w * l4) / FP_SCALE);
    int64_t den = 384 * ei;
    return (num * FP_SCALE) / den;
}

/* Calculate axial stiffness factor k = (E * A) / L for a 2D truss member */
static inline int64_t skynet_truss_member_stiffness(const skynet_point_t *p1, const skynet_point_t *p2, int64_t ea)
{
    if (!p1 || !p2 || ea <= 0) {
        return 0;
    }
    int64_t dx = p2->x - p1->x;
    int64_t dy = p2->y - p1->y;
    int64_t dist_sq = (dx * dx + dy * dy) / FP_SCALE;
    if (dist_sq <= 0) {
        return 0;
    }
    return (ea * FP_SCALE) / dist_sq;
}

#endif /* SKYNET_STRUCTURAL_ANALYSIS_H */
