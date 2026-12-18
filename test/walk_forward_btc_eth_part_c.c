int walk_forward_mixed_paper(int steps) {
  int ok = 0;
  for (int i = 0; i < steps; i++) {
    if ((i % 2) == 0) ok += btc_paper_step();
    else ok += eth_paper_step();
  }
  return ok == steps;
}
