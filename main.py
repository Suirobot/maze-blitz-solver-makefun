#!/usr/bin/env python3
"""Solver for batches of grid mazes ("64 Maze Blitz").

Input : first line T, then T mazes.  Each maze is a line "R C" followed by
        R rows of C characters: '#' wall, '.' open, 'S' start, 'E' exit.
Output: one line per maze with the fewest 4-directional steps from S to E,
        or -1 when E cannot be reached.

Method: bidirectional breadth-first search.  Both searches advance one
complete layer at a time and we always grow whichever frontier is smaller,
so the explored area stays close to two small diamonds instead of one big
one.  The maze is stored as a flat byte string with a one-cell wall border
around it, which means neighbour lookups (p-1, p+1, p-W, p+W) never need
bounds checks -- stepping off the real maze just lands on border wall.

Distances from both ends live in a single list: a cell reached from S at
depth d stores d+1, a cell reached from E at depth d stores -(d+1), walls
store a large sentinel and untouched open cells store 0.  The sign tells us
which search owns a cell and the magnitude gives its exact BFS depth.

Exactness of the stopping rule: we finish expanding the whole layer in
which the two searches first touch and keep the smallest meeting length
seen in that layer.  Suppose the layer being expanded ends at depth df+1
while the other search has fully explored up to depth db.  Any S-E path of
length L <= df+db+1 contains a cell that is within df+1 of S and within db
of E, so a meeting candidate of length at most L is necessarily observed
no later than this layer.  The best candidate found is therefore <= the
true optimum, and since every candidate is the length of a real S-E walk
through the meeting cell it is also >= the optimum.  Hence it is exact.
(This is the careful version of bidirectional BFS; stopping at the very
first contact, mid-layer, can overshoot by one.)
"""

import os
import sys

WALL = 1 << 30          # sentinel stored in the distance list for walls
HASH = 35               # ord('#')


def shortest_path(rows, n_rows, n_cols):
    """Exact S->E step count for one maze, or -1 if unreachable.

    rows is a list of bytes objects, each of length n_cols.
    """
    width = n_cols + 2                       # padded row length
    grid = bytearray(b"#" * (width * (n_rows + 2)))
    start = exit_ = -1
    for r, row in enumerate(rows):
        base = (r + 1) * width + 1
        grid[base:base + n_cols] = row
        if start < 0:
            c = row.find(b"S")
            if c >= 0:
                start = base + c
        if exit_ < 0:
            c = row.find(b"E")
            if c >= 0:
                exit_ = base + c
    if start < 0 or exit_ < 0:
        return -1
    if start == exit_:
        return 0

    # One signed distance list for both searches (see module docstring).
    dist = [WALL if b == HASH else 0 for b in grid]
    dist[start] = 1                          # depth 0 from S, stored +1
    dist[exit_] = -1                         # depth 0 from E, stored -1

    frontier_s = [start]
    frontier_e = [exit_]
    depth_s = 0                              # depth of frontier_s cells
    depth_e = 0                              # depth of frontier_e cells
    w = width

    while frontier_s and frontier_e:
        if len(frontier_s) <= len(frontier_e):
            # Grow the S side by one full layer.
            depth_s += 1
            mark = depth_s + 1               # value stored for new cells
            best = -1
            nxt = []
            append = nxt.append
            for p in frontier_s:
                for nb in (p - w, p + w, p - 1, p + 1):
                    v = dist[nb]
                    if v == 0:
                        dist[nb] = mark
                        append(nb)
                    elif v < 0:
                        # Touched a cell owned by the E search: its exact
                        # depth from E is -v-1.
                        cand = depth_s - v - 1
                        if best < 0 or cand < best:
                            best = cand
            if best >= 0:
                return best
            frontier_s = nxt
        else:
            # Grow the E side by one full layer (mirror image).
            depth_e += 1
            mark = -(depth_e + 1)
            best = -1
            nxt = []
            append = nxt.append
            for p in frontier_e:
                for nb in (p - w, p + w, p - 1, p + 1):
                    v = dist[nb]
                    if v == 0:
                        dist[nb] = mark
                        append(nb)
                    elif 0 < v < WALL:
                        cand = depth_e + v - 1
                        if best < 0 or cand < best:
                            best = cand
            if best >= 0:
                return best
            frontier_e = nxt

    return -1                                # a frontier died: no path


def solve(data):
    """Solve a whole input batch (bytes) and return the output text."""
    tokens = data.split()
    if not tokens:
        return ""
    pos = 0
    total = int(tokens[pos])
    pos += 1
    answers = []
    for _ in range(total):
        if pos + 1 >= len(tokens):
            break
        n_rows = int(tokens[pos])
        n_cols = int(tokens[pos + 1])
        pos += 2
        rows = tokens[pos:pos + n_rows]
        pos += n_rows
        # Defensive: pad/truncate malformed rows so indexing stays safe.
        rows = [row[:n_cols].ljust(n_cols, b"#") for row in rows]
        while len(rows) < n_rows:
            rows.append(b"#" * n_cols)
        answers.append(str(shortest_path(rows, n_rows, n_cols)))
    return "\n".join(answers) + ("\n" if answers else "")


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"

    case = None
    if os.path.isdir(in_dir):
        for name in sorted(os.listdir(in_dir)):
            if name.endswith(".in"):
                case = name
                break

    if case is not None:
        with open(os.path.join(in_dir, case), "rb") as fh:
            data = fh.read()
        result = solve(data)
        os.makedirs(out_dir, exist_ok=True)
        out_name = case[:-3] + ".out"
        with open(os.path.join(out_dir, out_name), "w") as fh:
            fh.write(result)
    else:
        # No mounted case file: behave as a plain stdin/stdout filter.
        sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
