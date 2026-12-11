def gen_numeric_edges():
    return [0, 1, -1, (1<<63)-1, -(1<<63), float('inf'), float('-inf'), float('nan')]

if __name__ == "__main__":
    print(gen_numeric_edges())
