double atrp(double h, double l, double c, double pc) {
    double tr = (h - l > c - pc ? h - l : c - pc);
    if (l - c > tr) tr = l - c;
    if (pc - h > tr) tr = pc - h;
    return (tr / c) * 100.0;
}
