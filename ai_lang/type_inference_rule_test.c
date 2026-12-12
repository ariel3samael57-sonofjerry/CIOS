// simple type inference rule test case
int infer_type(int x) {
    return x + 1;
}

int main(void) {
    return infer_type(0);
}
