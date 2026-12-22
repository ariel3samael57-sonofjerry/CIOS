static int pareto_dominates(const int *a, const int *b, int n) {
    int better = 0;
    for (int i = 0; i < n; i++) {
        if (a[i] > b[i]) better = 1;
        else if (a[i] < b[i]) return 0;
    }
    return better;
}

void pareto_front_track(int *front, int *points, int m, int n) {
    for (int i = 0; i < m; i++) {
        if (pareto_dominates(&points[i*n], front, n))
            for (int j = 0; j < n; j++) front[j] = points[i*n + j];
    }
}
