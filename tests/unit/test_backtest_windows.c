#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// Mock functions for different data sources
double* mock_gemini_data(int* size) {
    static double data[] = {1.0, 2.0, 3.0, 4.0, 5.0};
    *size = sizeof(data) / sizeof(data[0]);
    return data;
}

double* mock_groq_data(int* size) {
    static double data[] = {5.0, 4.0, 3.0, 2.0, 1.0};
    *size = sizeof(data) / sizeof(data[0]);
    return data;
}

double* mock_openrouter_data(int* size) {
    static double data[] = {2.5, 2.5, 2.5, 2.5, 2.5};
    *size = sizeof(data) / sizeof(data[0]);
    return data;
}

double* mock_local_data(int* size) {
    static double data[] = {3.0, 3.0, 3.0, 3.0, 3.0};
    *size = sizeof(data) / sizeof(data[0]);
    return data;
}

void test_backtest_windows() {
    int size;
    double* data;

    // Test Gemini data
    data = mock_gemini_data(&size);
    printf("Gemini Data: ");
    for (int i = 0; i < size; i++) {
        printf("%f ", data[i]);
    }
    printf("\n");

    // Test Groq data
    data = mock_groq_data(&size);
    printf("Groq Data: ");
    for (int i = 0; i < size; i++) {
        printf("%f ", data[i]);
    }
    printf("\n");

    // Test OpenRouter data
    data = mock_openrouter_data(&size);
    printf("OpenRouter Data: ");
    for (int i = 0; i < size; i++) {
        printf("%f ", data[i]);
    }
    printf("\n");

    // Test Local data
    data = mock_local_data(&size);
    printf("Local Data: ");
    for (int i = 0; i < size; i++) {
        printf("%f ", data[i]);
    }
    printf("\n");
}

int main() {
    test_backtest_windows();
    return 0;
}
