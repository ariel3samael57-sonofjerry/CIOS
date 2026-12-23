#ifndef SEAL_DIM_VALIDATOR_H
#define SEAL_DIM_VALIDATOR_H

/* Validate a dimensional expression string.
 * Returns 0 if the expression is syntactically valid, non-zero otherwise.
 * Supported syntax:
 *   - Base units: m, kg, s, A, K, mol, cd
 *   - Multiplication: '*', '.' (both treated as '*')
 *   - Division: '/'
 *   - Exponentiation: '^' followed by an optional sign and decimal integer
 *   - Whitespace is ignored.
 */
int dim_validate(const char *expr);

#endif /* SEAL_DIM_VALIDATOR_H */
