import csv
import io
import math
import random

def load_csv_text(text):
    if not text or not text.strip():
        raise ValueError
    f = io.StringIO(text)
    r = csv.reader(f)
    header = [h.strip() for h in next(r)]
    rows = []
    for row in r:
        if not row or all(c.strip() == '' for c in row):
            continue
        if len(row) != len(header):
            raise ValueError
        try:
            rows.append([float(x.strip()) for x in row])
        except ValueError:
            raise ValueError
    return header, rows

def load_xy(text, xcol, ycol):
    cols, rows = load_csv_text(text)
    try:
        xi = cols.index(xcol)
        yi = cols.index(ycol)
    except ValueError:
        raise ValueError
    xs = [r[xi] for r in rows]
    ys = [r[yi] for r in rows]
    return xs, ys

def normalize(values):
    if not values:
        return []
    n = len(values)
    mean = sum(values) / n
    var = sum((v - mean) ** 2 for v in values) / n
    if var == 0:
        return [0.0] * n
    sd = math.sqrt(var)
    return [(v - mean) / sd for v in values]

def split_train_test(rows, frac, seed):
    r = random.Random(seed)
    cp = rows[:]
    r.shuffle(cp)
    k = int(frac * len(rows))
    return cp[:k], cp[k:]

if __name__ == '__main__':
    assert load_csv_text("a,b\n1,2\n3,4") == (["a","b"], [[1.0,2.0],[3.0,4.0]])
    assert load_xy("a,b\n1,2\n3,4","a","b") == ([1.0,3.0],[2.0,4.0])
    assert normalize([1,2,3]) == [-1.224744871391589,0.0,1.224744871391589]
    assert normalize([5,5]) == [0.0,0.0]
    tr, te = split_train_test(list(range(10)),0.8,1)
    assert len(tr)==8 and len(te)==2 and sorted(tr+te)==list(range(10))
    tr2, te2 = split_train_test(list(range(10)),0.8,1)
    assert tr==tr2 and te==te2
    try:
        load_csv_text("")
    except ValueError:
        pass
    else:
        assert False
    try:
        load_csv_text("a,b\n1")
    except ValueError:
        pass
    else:
        assert False
    print("PASS")
