int kraken_fitness_sweep(int pop, int gens) {
  int best = 0;
  for (int g = 0; g < gens; g++) {
    for (int p = 0; p < pop; p++) {
      if ((p * g) > best) best = p * g;
    }
  }
  return best;
}
