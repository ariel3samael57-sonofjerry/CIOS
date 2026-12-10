typedef struct {
    int limit;
    int exposure;
} risk_point;

void generate_synthetic_risk_data(risk_point *points, int count, int seed) {
    for (int i = 0; i < count; i++) {
        points[i].limit = 1000 + (seed + i) % 500;
        points[i].exposure = (seed * i) % 2000;
    }
}
