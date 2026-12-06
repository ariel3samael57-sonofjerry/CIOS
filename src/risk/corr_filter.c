## paper evolve correlation filter
static double corr(const double *x, const double *y, unsigned n) {
    double sx=0,sy=0,sxy=0,sx2=0,sy2=0;
    for(unsigned i=0;i<n;i++){
        sx+=x[i]; sy+=y[i]; sxy+=x[i]*y[i];
        sx2+=x[i]*x[i]; sy2+=y[i]*y[i];
    }
    double num = n*sxy - sx*sy;
    double den = (n*sx2-sx*sx)*(n*sy2-sy*sy);
    return den>0 ? num/den : 0.0;
}

int prune_candidate(double corr_threshold, const double *series, unsigned assets, unsigned len) {
    for(unsigned i=0;i<assets;i++)
        for(unsigned j=i+1;j<assets;j++)
            if(corr(&series[i*len], &series[j*len], len) > corr_threshold)
                return 0;
    return 1;
}
