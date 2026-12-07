#ifndef AI_LANG_COMPLEX_H
#define AI_LANG_COMPLEX_H

typedef struct {
    double re;
    double im;
} complex;

complex cadd(complex a, complex b);

#endif
