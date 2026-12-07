typedef struct { int e[7]; } dimv;
static int eq(dimv a, dimv b){for(int i=0;i<7;i++)if(a.e[i]!=b.e[i])return 0;return 1;}
dimv mul(dimv a, dimv b){dimv r;for(int i=0;i<7;i++)r.e[i]=a.e[i]+b.e[i];return r;}
dimv div(dimv a, dimv b){dimv r;for(int i=0;i<7;i++)r.e[i]=a.e[i]-b.e[i];return r;}
int check(dimv a, dimv b, int op){
  if(op==0||op==1)return eq(a,b);
  return 1;
}
int linter_hook(dimv *t, int n){
  for(int i=1;i<n;i++)if(!check(t[i-1],t[i],0))return 0;
  return 1;
}
