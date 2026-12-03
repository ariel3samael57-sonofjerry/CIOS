typedef struct {
    double value;
    int dims[7];
} eng_unit;

eng_unit eng_mul(eng_unit a, eng_unit b);
eng_unit eng_div(eng_unit a, eng_unit b);
