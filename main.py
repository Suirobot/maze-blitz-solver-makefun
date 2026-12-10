"""Maze Blitz solver.

Reads the batch of mazes from the single file in /input/<id>.in and writes
one answer per maze (the fewest 4-directional steps from 'S' to 'E', or -1
when 'E' is unreachable) to /output/<id>.out.

Method: breadth-first search, layer by layer, over a flat grid padded with
a one-cell wall border, so neighbour checks need no bounds tests.
Standard library only.
"""

import os
import sys

WALL = 35  # '#'


def solve_one(grid, stride, start, goal):
    """Shortest path length from start to goal on the padded flat grid."""
    if start == goal:
        return 0
    seen = bytearray(len(grid))
    seen[start] = 1
    frontier = [start]
    dist = 0
    while frontier:
        dist += 1
        nxt = []
        append = nxt.append
        for cell in frontier:
            for nb in (cell - stride, cell + stride, cell - 1, cell + 1):
                if grid[nb] != WALL and not seen[nb]:
                    if nb == goal:
                        return dist
                    seen[nb] = 1
                    append(nb)
        frontier = nxt
    return -1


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
    in_dir = "/input"
    if os.path.isdir(in_dir):
        names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
        if names:
            name = names[0]
            with open(os.path.join(in_dir, name), "rb") as fh:
                data = fh.read()
            answers = solve_batch(data)
            out_name = name[:-3] + ".out"
            os.makedirs("/output", exist_ok=True)
            with open(os.path.join("/output", out_name), "wb") as fh:
                fh.write(("\n".join(map(str, answers)) + "\n").encode())
            return
    # Fallback for manual runs outside the grader: stdin -> stdout.
    data = sys.stdin.buffer.read()
    if data.strip():
        answers = solve_batch(data)
        sys.stdout.write("\n".join(map(str, answers)) + "\n")


if __name__ == "__main__":
    main()
