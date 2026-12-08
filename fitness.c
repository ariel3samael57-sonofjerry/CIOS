double paper_mo_fitness(double profit, double drawdown, double factor) {
  if (factor <= 0.0) factor = 1.0;
  return (profit * factor) - (drawdown * 0.5);
}
