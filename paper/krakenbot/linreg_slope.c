/* paper-only linear regression slope indicator */
double linreg_slope(const double *x, const double *y, int n) {
    double sumx=0, sumy=0, sumxy=0, sumx2=0;
    for(int i=0;i<n;i++){ sumx+=x[i]; sumy+=y[i]; sumxy+=x[i]*y[i]; sumx2+=x[i]*x[i]; }
    double d = n*sumx2 - sumx*sumx;
    if(d==0) return 0;
    return (n*sumxy - sumx*sumy)/d;
}
