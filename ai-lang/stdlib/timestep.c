int cios_timestep(int *t, int max) {
  if (*t < max) { (*t)++; return 1; }
  return 0;
}
