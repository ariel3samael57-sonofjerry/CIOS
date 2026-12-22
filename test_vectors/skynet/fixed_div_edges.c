static const struct { int64_t n,d,q,r; } v[] = {
{0,1,0,0},{1,1,1,0},{INT64_MAX,1,INT64_MAX,0},
{1,0,0,0},{-1,1,-1,0},{INT64_MIN,-1,INT64_MIN,0},
};
int main(void){return v[0].n==0?0:1;}
