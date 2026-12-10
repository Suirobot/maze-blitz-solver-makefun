"""Maze Blitz solver.

Reads the batch of mazes from the single file in /input/<id>.in and writes
one answer per maze (the fewest 4-directional steps from 'S' to 'E', or -1
when 'E' is unreachable) to /output/<id>.out.

Method: bidirectional breadth-first search, layer by layer, over a flat
grid padded with a one-cell wall border, so neighbour checks need no
bounds tests. The search expands the smaller frontier from both 'S' and
'E' and stops when the two visited regions meet, which also makes mazes
whose start or exit sits in a small walled pocket finish almost at once.
Standard library only.
"""

import os
import sys

WALL = 35  # '#'


def solve_one(grid, stride, start, goal):
    """Shortest path length from start to goal on the padded flat grid.

    Bidirectional BFS. dist_f / dist_b hold the exact BFS depth of every
    visited cell from 'S' / from 'E' (-1 = unvisited). A contact is checked
    on every new visit; once a contact of length `best` exists and the two
    frontier depths df, db satisfy best <= df + db + 1, no undiscovered
    path can be shorter (any S-E path of length <= df + db would already
    have produced a contact), so `best` is exact.
    """
    if start == goal:
        return 0
    n = len(grid)
    dist_f = [-1] * n
    dist_b = [-1] * n
    dist_f[start] = 0
    dist_b[goal] = 0
    front_f = [start]
    front_b = [goal]
    df = db = 0
    best = -1
    while front_f and front_b:
        if best != -1 and best <= df + db + 1:
            return best
        # Expand the smaller frontier by one full layer.
        if len(front_f) <= len(front_b):
            df += 1
            nxt = []
            append = nxt.append
            for cell in front_f:
                for nb in (cell - stride, cell + stride, cell - 1, cell + 1):
                    if grid[nb] != WALL and dist_f[nb] == -1:
                        dist_f[nb] = df
                        other = dist_b[nb]
                        if other != -1:
                            cand = df + other
                            if best == -1 or cand < best:
                                best = cand
                        append(nb)
            front_f = nxt
        else:
            db += 1
            nxt = []
            append = nxt.append
            for cell in front_b:
                for nb in (cell - stride, cell + stride, cell - 1, cell + 1):
                    if grid[nb] != WALL and dist_b[nb] == -1:
                        dist_b[nb] = db
                        other = dist_f[nb]
                        if other != -1:
                            cand = db + other
                            if best == -1 or cand < best:
                                best = cand
                        append(nb)
            front_b = nxt
    return best


def solve_batch(data):
    """Parse the whole input (bytes) and return the list of answers."""
    lines = data.split(b"\n")
    t = int(lines[0])
    pos = 1
    answers = []
    for _ in range(t):
        rc = lines[pos]
        pos += 1
        sp = rc.index(b" ")
        rows = int(rc[:sp])
        cols = int(rc[sp + 1:])
        stride = cols + 2
        grid = bytearray(b"#" * stride)
        start = goal = -1
        for r in range(rows):
            line = lines[pos]
            pos += 1
            base = (r + 1) * stride + 1
            s = line.find(b"S")
            if s != -1:
                start = base + s
            e = line.find(b"E")
            if e != -1:
                goal = base + e
            grid += b"#"
            grid += line
            grid += b"#"
        grid += b"#" * stride
        answers.append(solve_one(grid, stride, start, goal))
    return answers


def main():
    # The grader mounts the case at /input and /output and also names those
    # directories in MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR (on a local
    # process-driver run they point at the host's scratch directories).
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if os.path.isdir(in_dir):
        names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
        if names:
            name = names[0]
            with open(os.path.join(in_dir, name), "rb") as fh:
                data = fh.read()
            answers = solve_batch(data)
            out_name = name[:-3] + ".out"
            os.makedirs(out_dir, exist_ok=True)
            with open(os.path.join(out_dir, out_name), "wb") as fh:
                fh.write(("\n".join(map(str, answers)) + "\n").encode())
            return
    # Fallback for manual runs outside the grader: stdin -> stdout.
    data = sys.stdin.buffer.read()
    if data.strip():
        answers = solve_batch(data)
        sys.stdout.write("\n".join(map(str, answers)) + "\n")


if __name__ == "__main__":
    main()
