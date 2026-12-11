#ifndef SEAL_VECTOR_NORM_H
#define SEAL_VECTOR_NORM_H
static inline double seal_norm_l2(const double *v, int n){double s=0;for(int i=0;i<n;i++)s+=v[i]*v[i];return s;}
static inline double seal_norm_l1(const double *v, int n){double s=0;for(int i=0;i<n;i++)s+=v[i]<0?-v[i]:v[i];return s;}
#endif
