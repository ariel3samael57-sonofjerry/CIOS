typedef struct { double x, y; } Vec2;
static Vec2 vadd(Vec2 a, Vec2 b){ return (Vec2){a.x+b.x,a.y+b.y}; }
static Vec2 vscale(Vec2 a, double s){ return (Vec2){a.x*s,a.y*s}; }
typedef struct { Vec2 p, v; } Particle;
void step(Particle *ps, int n, double dt) {
  for(int i=0;i<n;i++){
    ps[i].v = vadd(ps[i].v, vscale(ps[i].p, -0.01*dt));
    ps[i].p = vadd(ps[i].p, vscale(ps[i].v, dt));
  }
}
