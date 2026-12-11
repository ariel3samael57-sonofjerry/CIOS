int skynet_det2(int a, int b, int c, int d) {
    long long det = (long long)a * d - (long long)b * c;
    if (det < -2147483648LL || det > 2147483647LL) return 0;
    return (int)det;
}
