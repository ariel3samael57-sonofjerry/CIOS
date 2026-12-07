typedef struct {
    double value;
    char unit[8];
} unit_float;

unit_float uf_make(double v, const char *u);
double uf_convert(unit_float x, const char *to);
