## SEAL 2-Body Orbital Simulator

Implements two-body motion via SEAL. Linalg features used: matrix_multiply for state transition, vector_add for acceleration sum, vector_norm for distance, outer_product for tensor updates, and solve_linear for velocity corrections. All ops stay in fixed-point SEAL arithmetic. No secrets, testnet only. Paper simulation validates Keplerian elements over 100 steps.
