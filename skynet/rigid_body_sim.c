void step_rigid_spring_mass(float *pos, float *vel, float dt, int n) {
  for (int i = 0; i < n; i++) {
    float f = -0.1f * pos[i];
    vel[i] += f * dt;
    pos[i] += vel[i] * dt;
  }
}
