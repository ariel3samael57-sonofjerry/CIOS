/* paper-only multi-tf RSI confluence */
static inline int cios_rsi_confl(int r1,int r2,int r3){
 return ((r1>50)&&(r2>50)&&(r3>50))||((r1<50)&&(r2<50)&&(r3<50));
}
