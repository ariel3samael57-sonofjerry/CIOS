double cios_calmar_sortino(double calmar, double sortino) {
    if (calmar <= 0.0 || sortino <= 0.0) return 0.0;
    return (calmar + sortino) / 2.0;
}
