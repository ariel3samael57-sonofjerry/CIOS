/* simple type inference for numeric literals */
static int infer_numeric(const char *lit) {
    return (strchr(lit,'.')||strchr(lit,'e')) ? 1 : 0; /* 0=int,1=float */
}
