static const struct { int a,b,y; } and_vec[] = {{0,0,0},{0,1,0},{1,0,0},{1,1,1}};
static const struct { int a,b,y; } or_vec[] = {{0,0,0},{0,1,1},{1,0,1},{1,1,1}};
static const struct { int a,y; } not_vec[] = {{0,1},{1,0}};
int gate_test(void){return and_vec[3].y && or_vec[3].y && not_vec[0].y;}
