void equity_compare(int caps[], int n) {
  for (int i=0; i<n; i++) {
    double eq = 1.0;
    for (int l=0; l<100; l++) eq *= (1.0 + 0.01*caps[i]);
  }
}
