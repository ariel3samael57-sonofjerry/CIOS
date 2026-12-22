#include <cios/test.h>
#include <cios/ai_lang/matrix.h>

static void test_matrix_add(void)
{
    float a[4] = {1, 2, 3, 4};
    float b[4] = {5, 6, 7, 8};
    float r[4];
    cios_matrix_add(r, a, b, 2, 2);
    TEST_EQ(r[0], 6.0f);
    TEST_EQ(r[1], 8.0f);
    TEST_EQ(r[2], 10.0f);
    TEST_EQ(r[3], 12.0f);
}

static void test_matrix_mul(void)
{
    float a[4] = {1, 2, 3, 4};
    float b[4] = {2, 0, 1, 2};
    float r[4];
    cios_matrix_mul(r, a, b, 2, 2, 2);
    TEST_EQ(r[0], 4.0f);
    TEST_EQ(r[1], 4.0f);
    TEST_EQ(r[2], 10.0f);
    TEST_EQ(r[3], 8.0f);
}

static void test_matrix_identity(void)
{
    float m[9];
    cios_matrix_identity(m, 3);
    TEST_EQ(m[0], 1.0f); TEST_EQ(m[1], 0.0f); TEST_EQ(m[2], 0.0f);
    TEST_EQ(m[3], 0.0f); TEST_EQ(m[4], 1.0f); TEST_EQ(m[5], 0.0f);
    TEST_EQ(m[6], 0.0f); TEST_EQ(m[7], 0.0f); TEST_EQ(m[8], 1.0f);
}

static void test_matrix_det_2x2(void)
{
    float m[4] = {4, 3, 2, 1};
    float det = cios_matrix_det(m, 2);
    TEST_EQ(det, -2.0f);
}

static void test_matrix_det_3x3(void)
{
    float m[9] = {1, 2, 3, 0, 1, 4, 5, 6, 0};
    float det = cios_matrix_det(m, 3);
    TEST_EQ(det, 1.0f);
}

static void test_matrix_inv_2x2(void)
{
    float m[4] = {4, 7, 2, 6};
    float inv[4];
    int ok = cios_matrix_inv(inv, m, 2);
    TEST_TRUE(ok);
    TEST_NEAR(inv[0], 0.6f, 1e-6);
    TEST_NEAR(inv[1], -0.7f, 1e-6);
    TEST_NEAR(inv[2], -0.2f, 1e-6);
    TEST_NEAR(inv[3], 0.4f, 1e-6);
}

static void test_matrix_solve_2x2(void)
{
    float a[4] = {2, 1, 1, 3};
    float b[2] = {8, 13};
    float x[2];
    int ok = cios_matrix_solve(x, a, b, 2);
    TEST_TRUE(ok);
    TEST_NEAR(x[0], 1.0f, 1e-6);
    TEST_NEAR(x[1], 2.0f, 1e-6);
}

static void test_matrix_solve_3x3(void)
{
    float a[9] = {2, 1, -1, -3, -1, 2, -2, 1, 2};
    float b[3] = {8, -11, -3};
    float x[3];
    int ok = cios_matrix_solve(x, a, b, 3);
    TEST_TRUE(ok);
    TEST_NEAR(x[0], 2.0f, 1e-6);
    TEST_NEAR(x[1], 3.0f, 1e-6);
    TEST_NEAR(x[2], -1.0f, 1e-6);
}

static void test_matrix_singular(void)
{
    float a[4] = {1, 2, 2, 4};
    float b[2] = {3, 6};
    float x[2];
    int ok = cios_matrix_solve(x, a, b, 2);
    TEST_FALSE(ok);
}

TEST_LIST = {
    {"matrix_add", test_matrix_add},
    {"matrix_mul", test_matrix_mul},
    {"matrix_identity", test_matrix_identity},
    {"matrix_det_2x2", test_matrix_det_2x2},
    {"matrix_det_3x3", test_matrix_det_3x3},
    {"matrix_inv_2x2", test_matrix_inv_2x2},
    {"matrix_solve_2x2", test_matrix_solve_2x2},
    {"matrix_solve_3x3", test_matrix_solve_3x3},
    {"matrix_singular", test_matrix_singular},
    {NULL, NULL}
};
