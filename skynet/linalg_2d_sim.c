typedef struct { float x, y; } vec2;
vec2 vadd(vec2 a, vec2 b) { return (vec2){a.x+b.x, a.y+b.y}; }
int main(void) {
    vec2 a = {1,2}, b = {3,4};
    vec2 c = vadd(a, b);
    (void)c;
    return 0;
}
