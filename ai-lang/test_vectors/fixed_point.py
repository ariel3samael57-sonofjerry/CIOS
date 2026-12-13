def gen_fixed_vectors(n=8):
    v = []
    for i in range(n):
        a = (i * 123) & 0xffff
        b = (i * 77) & 0xffff
        r = ((a * b) >> 8) & 0xffff
        v.append((a, b, r))
    return v

if __name__ == "__main__":
    print(gen_fixed_vectors())
