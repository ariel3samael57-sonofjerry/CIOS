def neighbors(grid, r, c):
    if not grid or not grid[0]:
        raise ValueError("empty grid")
    rows = len(grid)
    cols = len(grid[0])
    if r < 0 or r >= rows or c < 0 or c >= cols:
        raise ValueError("out of bounds")
    result = []
    if r > 0:
        result.append((r - 1, c))
    if r < rows - 1:
        result.append((r + 1, c))
    if c > 0:
        result.append((r, c - 1))
    if c < cols - 1:
        result.append((r, c + 1))
    return result

def flood_count(grid, r, c):
    if not grid or not grid[0]:
        raise ValueError("empty grid")
    rows = len(grid)
    cols = len(grid[0])
    if r < 0 or r >= rows or c < 0 or c >= cols:
        raise ValueError("out of bounds")
    target_val = grid[r][c]
    visited = [[False] * cols for _ in range(rows)]
    stack = [(r, c)]
    visited[r][c] = True
    count = 0
    while stack:
        cr, cc = stack.pop()
        if grid[cr][cc] == target_val:
            count += 1
            for nr, nc in neighbors(grid, cr, cc):
                if not visited[nr][nc] and grid[nr][nc] == target_val:
                    visited[nr][nc] = True
                    stack.append((nr, nc))
    return count

if __name__ == "__main__":
    g = [[1, 1, 0], [1, 0, 0], [0, 0, 1]]
    assert flood_count(g, 0, 0) == 3
    assert flood_count(g, 2, 2) == 1
    assert flood_count(g, 0, 2) == 5
    assert neighbors(g, 0, 0) == [(1, 0), (0, 1)]
    try:
        flood_count(g, -1, 0)
        assert False
    except ValueError:
        pass
    print("PASS")
