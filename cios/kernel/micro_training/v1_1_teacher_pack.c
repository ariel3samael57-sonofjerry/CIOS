#include <stdio.h>

void run_teacher(const char* teacher_name) {
    printf("Running teacher: %s\n", teacher_name);
}

int main() {
    const char* teachers[] = {"mellum", "qwen14b", "r1-14b", "deepseek-moe", "gpt-oss-20b"};
    int num_teachers = sizeof(teachers) / sizeof(teachers[0]);

    for (int i = 0; i < num_teachers; i++) {
        run_teacher(teachers[i]);
    }

    return 0;
}

