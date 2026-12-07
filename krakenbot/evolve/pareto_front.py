def nondominated_sort(points):
    if not points:
        return []

    dominated = [False] * len(points)
    front = []

    for i in range(len(points)):
        for j in range(len(points)):
            if i != j and dominates(j, i, points):
                dominated[i] = True
                break
        else:
            front.append(i)

    fronts = [front]
    while front:
        next_front = []
        for i in front:
            for j in range(len(points)):
                if i != j and dominates(i, j, points):
                    dominated[j] = True
                elif i != j and dominates(j, i, points):
                    next_front.append(j)
        front = [j for j in next_front if not dominated[j]]
        if front:
            fronts.append(front)

    return [[points[i] for i in front] for front in fronts]

def dominates(a, b, points):
    return all(points[a][i] >= points[b][i] for i in range(len(points[0]))) and any(points[a][i] > points[b][i] for i in range(len(points[0])))

if __name__ == "__main__":
    points = [(1, 5), (2, 3), (3, 2), (5, 1), (2, 2), (4, 4)]
    fronts = nondominated_sort(points)
    assert fronts == [[(1, 5), (4, 4), (5, 1)], [(2, 3), (3, 2)], [(2, 2)]], "Test failed"
    print("PASS")
