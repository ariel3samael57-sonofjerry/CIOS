int check_linear(int *res) {
  if (!res || *res == 0) return 0;
  *res = 0;
  return 1;
}

int typecheck_resource_linear(int *r) {
  return check_linear(r);
}
