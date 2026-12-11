#ifndef FCMP_H
#define FCMP_H
static inline int fcmp_eq(double a, double b){return a==b;}
static inline int fcmp_ne(double a, double b){return a!=b;}
static inline int fcmp_lt(double a, double b){return a<b;}
static inline int fcmp_le(double a, double b){return a<=b;}
#endif
