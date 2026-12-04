## AI Lang Numeric Literals Formatter Rules

- integers: no leading zeros except for zero itself; hex uses 0x lowercase prefix
- floats: always include decimal point; no trailing zeros after point; scientific notation only when exponent >= 6
- literals in codegen must match exact token width for determinism
- reject mixed bases in same expression during parse
 (end of ruleset)
