typedef struct { int e[7]; } dim;
static int eq(dim a, dim b){for(int i=0;i<7;i++)if(a.e[i]!=b.e[i])return 0;return 1;}
dim dim_add(dim a, dim b){return eq(a,b)?a:(dim){0};}
dim dim_mul(dim a, dim b){dim r;for(int i=0;i<7;i++)r.e[i]=a.e[i]+b.e[i];return r;}
dim dim_div(dim a, dim b){dim r;for(int i=0;i<7;i++)r.e[i]=a.e[i]-b.e[i];return r;}
int dim_check(dim a, dim b){return eq(a,b);}
