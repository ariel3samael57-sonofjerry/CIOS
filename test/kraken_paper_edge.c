static int test_nan(void) {
    double v = nan_indicator(0.0/0.0);
    return v == 0.0;
}
static int test_flat(void) {
    double s[4] = {1.0,1.0,1.0,1.0};
    return flat_indicator(s,4) == 1;
}
static int test_vol(void) {
    double s[3] = {1.0,100.0,1.0};
    return vol_indicator(s,3) > 50.0;
}
int main(void){return !(test_nan()&&test_flat()&&test_vol());}
