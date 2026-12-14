void walk_forward_embargo(int *folds, int embargo) {
  for (int i = 0; i < 5; i++) {
    folds[i] += embargo;
  }
}
