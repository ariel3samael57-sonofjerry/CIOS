/* paper-only Monte-Carlo position sizing */
static unsigned long long rng = 0x123456789abcdef0ULL;
static inline unsigned long long mc_next(void){rng=rng*6364136223846793005ULL+1;return rng>>32;}
void mc_position_sizing(int runs,double* equity){
  for(int i=0;i<runs;i++){
    double r=(mc_next()%10001)/10000.0*0.2-0.1;
    equity[i]=equity[i>0?i-1:0]*(1.0+r);
  }
}
