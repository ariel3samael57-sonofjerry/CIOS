#include <stdio.h>
#include <math.h>

static int test_units_conversion(void) {
    double meters = 100.0;
    double feet = meters * 3.28084;
    if (fabs(feet - 328.084) > 1e-3) {
        printf("FAIL: meters to feet conversion incorrect\n");
        return 1;
    }

    double kilograms = 5.0;
    double pounds = kilograms * 2.20462;
    if (fabs(pounds - 11.0231) > 1e-3) {
        printf("FAIL: kilograms to pounds conversion incorrect\n");
        return 1;
    }

    double celsius = 25.0;
    double fahrenheit = (celsius * 9.0 / 5.0) + 32.0;
    if (fabs(fahrenheit - 77.0) > 1e-3) {
        printf("FAIL: celsius to fahrenheit conversion incorrect\n");
        return 1;
    }

    double seconds = 3600.0;
    double hours = seconds / 3600.0;
    if (fabs(hours - 1.0) > 1e-9) {
        printf("FAIL: seconds to hours conversion incorrect\n");
        return 1;
    }

    printf("PASS: units conversion tests\n");
    return 0;
}

int main(void) {
    int result = test_units_conversion();
    if (result != 0) {
        return 1;
    }
    return 0;
}
