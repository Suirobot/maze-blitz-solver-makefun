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

Distances from both ends live in a single list: untouched open cells store
0, walls store 1, a cell reached from S at depth d stores d+2 and a cell
reached from E at depth d stores -(d+2).  The sign tells us which search
owns a cell and the magnitude gives its exact BFS depth.  Keeping the wall
marker at 1 (instead of a large sentinel) lets the initial list be built
entirely in C: bytes.translate maps '#' to 1 and everything else to 0, and
list() on the translated bytes yields the starting distances.  That
replaces a Python-level list comprehension over every cell, which used to
cost a noticeable share of the runtime on large batches.  The BFS inner
loop is likewise unrolled over the four neighbours instead of building a
tuple of neighbour indices for every frontier cell.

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

WALL = 1 << 30          # "no meeting yet" sentinel for the best candidate
HASH = 35               # ord('#')
# Translation table for building the initial distance list in C (see the
# module docstring): '#' -> 1 (wall), every other byte -> 0 (open).
TO_DIST = bytes(1 if i == HASH else 0 for i in range(256))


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

    # One signed distance list for both searches (see module docstring),
    # built in C via translate + list() instead of a per-cell Python loop.
    dist = list(grid.translate(TO_DIST))
    dist[start] = 2                          # depth 0 from S, stored +(0+2)
    dist[exit_] = -2                         # depth 0 from E, stored -(0+2)

    frontier_s = [start]
    frontier_e = [exit_]
    depth_s = 0                              # depth of frontier_s cells
    depth_e = 0                              # depth of frontier_e cells
    w = width

    while frontier_s and frontier_e:
        if len(frontier_s) <= len(frontier_e):
            # Grow the S side by one full layer.  The four neighbours are
            # unrolled (no per-cell tuple) since this is the hot loop.
            # A neighbour with v < 0 is owned by the E search at exact
            # depth -v-2, so meeting it gives a path of depth_s + (-v-2).
            depth_s += 1
            mark = depth_s + 2               # value stored for new cells
            best = WALL
            nxt = []
            append = nxt.append
            d = dist
            for p in frontier_s:
                nb = p - w
                v = d[nb]
                if v == 0:
                    d[nb] = mark
                    append(nb)
                elif v < 0:
                    cand = depth_s - v - 2
                    if cand < best:
                        best = cand
                nb = p + w
                v = d[nb]
                if v == 0:
                    d[nb] = mark
                    append(nb)
                elif v < 0:
                    cand = depth_s - v - 2
                    if cand < best:
                        best = cand
                nb = p - 1
                v = d[nb]
                if v == 0:
                    d[nb] = mark
                    append(nb)
                elif v < 0:
                    cand = depth_s - v - 2
                    if cand < best:
                        best = cand
                nb = p + 1
                v = d[nb]
                if v == 0:
                    d[nb] = mark
                    append(nb)
                elif v < 0:
                    cand = depth_s - v - 2
                    if cand < best:
                        best = cand
            if best < WALL:
                return best
            frontier_s = nxt
        else:
            # Grow the E side by one full layer (mirror image, unrolled).
            # A neighbour with v > 1 is owned by the S search at exact
            # depth v-2 (v == 1 is a wall), so meeting it gives a path of
            # depth_e + (v-2).
            depth_e += 1
            mark = -(depth_e + 2)
            best = WALL
            nxt = []
            append = nxt.append
            d = dist
            for p in frontier_e:
                nb = p - w
                v = d[nb]
                if v == 0:
                    d[nb] = mark
                    append(nb)
                elif v > 1:
                    cand = depth_e + v - 2
                    if cand < best:
                        best = cand
                nb = p + w
                v = d[nb]
                if v == 0:
                    d[nb] = mark
                    append(nb)
                elif v > 1:
                    cand = depth_e + v - 2
                    if cand < best:
                        best = cand
                nb = p - 1
                v = d[nb]
                if v == 0:
                    d[nb] = mark
                    append(nb)
                elif v > 1:
                    cand = depth_e + v - 2
                    if cand < best:
                        best = cand
                nb = p + 1
                v = d[nb]
                if v == 0:
                    d[nb] = mark
                    append(nb)
                elif v > 1:
                    cand = depth_e + v - 2
                    if cand < best:
                        best = cand
            if best < WALL:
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
        # Well-formed rows (the normal case) are kept as-is, without the
        # copy a slice would make for every row of every maze.
        rows = [row if len(row) == n_cols
                else row[:n_cols].ljust(n_cols, b"#") for row in rows]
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
