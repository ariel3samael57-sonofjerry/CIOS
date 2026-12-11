/* unit-safe arith type rule */
int typecheck_unit_arith(int t1, int t2, int op) {
    if (t1 == t2) return t1;
    if (op == 0 || op == 1) return (t1 > t2 ? t1 : t2);
    return 0;
}
