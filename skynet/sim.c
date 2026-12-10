void step2d(float *p, float *v, int n, float dt) {
  for (int i = 0; i < n; i++) {
    p[i*2+0] += v[i*2+0] * dt;
    p[i*2+1] += v[i*2+1] * dt;
  }
}
