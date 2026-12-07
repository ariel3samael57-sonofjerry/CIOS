import random

def load_csv_text(text):
    lines = text.strip().split('\n')
    if not lines:
        raise ValueError("Empty text")
    header = lines[0].strip().split(',')
    rows = []
    for line in lines[1:]:
        if line:
            row = [float(x.strip()) for x in line.split(',')]
            rows.append(row)
    return header, rows

def load_xy(text, xcol, ycol):
    header, rows = load_csv_text(text)
    xs = [row[header.index(xcol)] for row in rows]
    ys = [row[header.index(ycol)] for row in rows]
    return xs, ys

def normalize(values):
    mean = sum(values) / len(values)
    variance = sum((x - mean) ** 2 for x in values) / len(values)
    stdev = variance ** 0.5
    if stdev == 0:
        return [0.0] * len(values)
    return [(x - mean) / stdev for x in values]

def split_train_test(rows, frac, seed):
    random.seed(seed)
    shuffled_rows = random.sample(rows, len(rows))
    train_size = int(frac * len(shuffled_rows))
    train = shuffled_rows[:train_size]
    test = shuffled_rows[train_size:]
    return train, test

if __name__ == "__main__":
    assert load_csv_text("a,b\n1,2\n3,4") == (["a", "b"], [[1.0, 2.0], [3.0, 4.0]])
    assert load_xy("a,b\n1,2\n3,4", "a", "b") == ([1.0, 3.0], [2.0, 4.0])
    assert normalize([1, 2, 3]) == [-1.224744871391589, 0.0, 1.224744871391589]
    assert normalize([5, 5]) == [0.0, 0.0]
    assert split_train_test(list(range(10)), 0.8, 1) == ([0, 1, 2, 3, 4, 5, 6, 7], [8, 9])
    print("PASS")
