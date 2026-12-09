/* paper-only Pareto front (freestanding C11) */
void pareto_front(double *fit, int n, int *front) {
    for (int i = 0; i < n; i++) front[i] = 1;
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            if (fit[j] < fit[i]) front[i] = 0;
}
