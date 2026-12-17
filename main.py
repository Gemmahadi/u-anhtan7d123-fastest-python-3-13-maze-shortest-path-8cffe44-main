"""Fastest maze shortest-path solver for the make.fun bounty.

Strategy (chosen from the rules' own timing notes: a level-at-a-time
search from both ends over a byte grid padded with a wall border beat
the plain one-ended reference, and a whole-grid bitset search timed
out on long corridors):

* Parse the whole input file as bytes and split mazes on blank lines.
* A maze with no walls at all is answered by Manhattan distance.
* Otherwise pad the grid with a one-cell wall border inside a
  bytearray, so neighbour steps need no bounds or column checks:
  a wall byte blocks every step off the edge and around row ends.
* Bidirectional breadth-first search, always expanding the smaller
  frontier one level at a time.  Cells reached from S are marked 1,
  cells reached from E are marked 2, walls stay '#'.  A parallel
  list holds signed distances (positive from S, negative from E),
  so the first time the two searches touch, the exact meeting
  length is known; the search stops once no later meeting could
  beat the best length already seen.
"""

import os


def solve_maze(maze):
    rows = maze.split(b"\n")
    cols = len(rows[0])
    flat = b"".join(rows)
    start = flat.find(83)  # 'S'
    exit_ = flat.find(69)  # 'E'
    sr, sc = divmod(start, cols)
    er, ec = divmod(exit_, cols)
    manhattan = abs(sr - er) + abs(sc - ec)
    if manhattan == 1:
        return 1
    if flat.count(35) == 0:  # no '#' anywhere: open grid
        return manhattan

    width = cols + 2
    border = b"#" * width
    grid = bytearray(
        b"".join([border] + [b"#" + row + b"#" for row in rows] + [border])
    )
    s_pos = (sr + 1) * width + sc + 1
    e_pos = (er + 1) * width + ec + 1
    grid[s_pos] = 1
    grid[e_pos] = 2
    dist = [0] * len(grid)
    dist[s_pos] = 1
    dist[e_pos] = -1

    front_s = [s_pos]
    front_e = [e_pos]
    depth_s = 0
    depth_e = 0
    best = -1

    while front_s and front_e:
        if best >= 0 and depth_s + depth_e + 1 >= best:
            break
        if len(front_s) <= len(front_e):
            depth_s += 1
            nxt = []
            append = nxt.append
            for pos in front_s:
                nb = pos - 1
                cell = grid[nb]
                if cell == 46:  # '.'
                    grid[nb] = 1
                    dist[nb] = depth_s + 1
                    append(nb)
                elif cell == 2:
                    cand = depth_s - dist[nb] - 1
                    if best < 0 or cand < best:
                        best = cand
                nb = pos + 1
                cell = grid[nb]
                if cell == 46:
                    grid[nb] = 1
                    dist[nb] = depth_s + 1
                    append(nb)
                elif cell == 2:
                    cand = depth_s - dist[nb] - 1
                    if best < 0 or cand < best:
                        best = cand
                nb = pos - width
                cell = grid[nb]
                if cell == 46:
                    grid[nb] = 1
                    dist[nb] = depth_s + 1
                    append(nb)
                elif cell == 2:
                    cand = depth_s - dist[nb] - 1
                    if best < 0 or cand < best:
                        best = cand
                nb = pos + width
                cell = grid[nb]
                if cell == 46:
                    grid[nb] = 1
                    dist[nb] = depth_s + 1
                    append(nb)
                elif cell == 2:
                    cand = depth_s - dist[nb] - 1
                    if best < 0 or cand < best:
                        best = cand
            front_s = nxt
        else:
            depth_e += 1
            nxt = []
            append = nxt.append
            for pos in front_e:
                nb = pos - 1
                cell = grid[nb]
                if cell == 46:
                    grid[nb] = 2
                    dist[nb] = -depth_e - 1
                    append(nb)
                elif cell == 1:
                    cand = depth_e + dist[nb] - 1
                    if best < 0 or cand < best:
                        best = cand
                nb = pos + 1
                cell = grid[nb]
                if cell == 46:
                    grid[nb] = 2
                    dist[nb] = -depth_e - 1
                    append(nb)
                elif cell == 1:
                    cand = depth_e + dist[nb] - 1
                    if best < 0 or cand < best:
                        best = cand
                nb = pos - width
                cell = grid[nb]
                if cell == 46:
                    grid[nb] = 2
                    dist[nb] = -depth_e - 1
                    append(nb)
                elif cell == 1:
                    cand = depth_e + dist[nb] - 1
                    if best < 0 or cand < best:
                        best = cand
                nb = pos + width
                cell = grid[nb]
                if cell == 46:
                    grid[nb] = 2
                    dist[nb] = -depth_e - 1
                    append(nb)
                elif cell == 1:
                    cand = depth_e + dist[nb] - 1
                    if best < 0 or cand < best:
                        best = cand
            front_e = nxt

    return best


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read().strip(b"\n")
    answers = [str(solve_maze(maze)) for maze in data.split(b"\n\n")]
    os.makedirs(out_dir, exist_ok=True)
    out_name = name.rsplit(".", 1)[0] + ".out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
