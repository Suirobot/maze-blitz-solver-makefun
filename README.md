# maze-blitz-solver-makefun

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Suirobot/maze-blitz-solver-makefun/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Suirobot/maze-blitz-solver-makefun/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

A fast Python 3.13 solver for batches of grid mazes. For each maze it finds the fewest 4-directional steps from 'S' to 'E' (or -1 when 'E' is unreachable) with a bidirectional breadth-first search over a flat, wall-padded grid, using only the standard library. It reads the batch from the single file in /input and writes one answer per line to /output.

## Run it

```sh
mkdir -p /input /output && cp your-case.in /input/case.in && python3 main.py && cat /output/case.out
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=dtmbvfy0&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>
