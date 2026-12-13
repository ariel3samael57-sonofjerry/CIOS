def det(m):
    return m[0][0]*m[1][1] - m[0][1]*m[1][0]

def test_det():
    assert det([[1,2],[3,4]]) == -2
    assert det([[2,0],[0,3]]) == 6

test_det()
