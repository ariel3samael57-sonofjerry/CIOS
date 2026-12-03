#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

typedef struct {
    double f1;
    double f2;
} Solution;

int dominates(Solution a, Solution b) {
    return (a.f1 <= b.f1 && a.f2 <= b.f2) && (a.f1 < b.f1 || a.f2 < b.f2);
}

void archive(Solution *archive, int *size, Solution new_solution) {
    for (int i = 0; i < *size; i++) {
        if (dominates(archive[i], new_solution)) {
            return;
        }
        if (dominates(new_solution, archive[i])) {
            archive[i] = new_solution;
            return;
        }
    }
    archive[*size] = new_solution;
    (*size)++;
}

int main() {
    Solution archive[100];
    int size = 0;

    Solution new_solution1 = {0.5, 0.3};
    Solution new_solution2 = {0.4, 0.4};
    Solution new_solution3 = {0.6, 0.2};

    archive(archive, &size, new_solution1);
    archive(archive, &size, new_solution2);
    archive(archive, &size, new_solution3);

    for (int i = 0; i < size; i++) {
        printf("f1: %f, f2: %f\n", archive[i].f1, archive[i].f2);
    }

    return 0;
}
