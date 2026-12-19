# My framework for solving Advent of Code

- Downloads the puzzle text and your input.
- Runs your solution with time, CPU and memory stats.
- Checks it against the example and submits the answer.
- Remembers answers and rejected attempts.

## Setup

You need [uv](https://docs.astral.sh/uv/).

```bash
uv sync
```

Create a `.env` file in the project root with your session key from the AoC website:

```
SESSION_COOKIE=...
```

## Forking and updating

`main` contains only the framework; my solutions are on the `solutions` branch. Fork `main` and commit your
solutions to your fork. `main` never touches `challenges/_<year>/` or `state.json`, so updates leave your solutions
alone:

```bash
git remote add upstream https://github.com/LordOfReinkeness/advent-of-code.git   # once
git fetch upstream
git merge upstream/main
```

## Solving a day

```bash
uv run aoc init             # create today's files
uv run aoc run --test       # run on the example
uv run aoc run              # run on your input
uv run aoc submit           # run and submit
```

Choose another puzzle with `-y YEAR`, `-d DAY` and `-p PART`, or with `-f PATH`, a file of the day such as
`challenges/_2026/_7/part_1.py`: that's what editors can pass for the open file. Without them, these commands use the latest
event, today in AoC time (puzzles unlock at midnight EST) and the first unsolved part. If both parts are solved,
`run` runs both. `uv run aoc COMMAND --help` shows the defaults of every command.

`init` creates these files in `challenges/_<year>/_<day>/`:

| File | Purpose |
|---|---|
| `input_parse.py` | `parse_input(data)` turns the raw text into whatever you like |
| `part_1.py`, `part_2.py` | `solve(data)` gets the parsed data and returns the answer |
| `shared.py` | Code for both parts: `from .shared import build_grid` |
| `testdata.txt` | Paste the example here. Add `testdata_2.txt` if part 2 has its own. |
| `expected.json` | The example's results, such as `{"1": 11, "2": null}`, for PASS or FAIL |
| `input.txt`, `Puzzle_1.md`, `Puzzle_2.md` | Downloaded from AoC; part 2 once it is unlocked |

The parts don't import `parse_input`: `aoc` takes it from `input_parse.py`. Older solutions have
`main(data)` with the raw text instead of `solve(data)`, or import `parse_input` themselves. Both still work.

## Commands

| Command | Purpose |
|---|---|
| `aoc init` | Create a day, or whatever is missing in it. Never overwrites a file. |
| `aoc run` | Run a solution and compare it with the saved answer |
| `aoc submit` | Run on real input and submit |
| `aoc bench` | Measure solved parts repeatedly, each run in a fresh process |
| `aoc status` | Show progress |
| `aoc sync` | Fill in answers AoC already accepted |

Options of `aoc run`:

| Option | Effect |
|---|---|
| `-t`, `--test` | Use the example instead of your input |
| `-D`, `--debug` | Switch on debug code |
| `--memory` | Also measure the peak Python heap |
| `--profile` | Also show the slowest functions |

`--debug`, `--memory` and `--profile` distort the measured numbers. `--memory` and `--profile` can't be combined.

`submit` refuses `None`, empty values, the template text, values AoC already rejected and numbers that must be
too low or too high. It also refuses to submit during AoC's cooldown. `--force` overrides only rejected, too low and too high values.

## Debug code

```python
from aoc import debug

debug.print('position', x, y)   # prints only with --debug
debug.breakpoint()              # opens the debugger only with --debug

if debug:                       # for anything else
    animate_frames(frames)
```

New days already import `debug`. `submit` and `bench` always run with debug off, so the code can stay in.

## Example or real input

`testdata` is true while `aoc run --test` runs the example, also in `shared.py` and at module level. Use it where
the example differs from the real input:

```python
from aoc import testdata

size = 7 if testdata else 71
```

New days already import it. It is always false for the real input, `submit` and `bench`.

## Stats

A run shows its header, whatever your solution prints, then the answer with its stats:

```
── 2026 day 1 part 1 ─────────────────────────────────────────────────────────

Part 1: 182499840  ✓ Matches the saved answer
               wall        CPU       user        sys       CPU%   peak RSS     growth
  Parse     0.15 ms    0.16 ms    0.13 ms    0.02 ms          -    38.1 MB    +0.2 MB
  Solve     1.11 ms    0.47 ms    0.15 ms    0.32 ms        42%    38.3 MB    +0.2 MB
```

Solutions with `main(data)` have a single `Run` line. Colors are off if the output is piped or `NO_COLOR` is set.

`CPU%` is CPU time divided by wall time: low means waiting, over 100% means several threads. Peak RSS is the
memory of the whole process, including Python and imported packages. It never falls within a process, so use `-p 2`
for a clean number for part 2.

## Utils

`src/utils` holds helpers for solutions, one file per topic. To add one, create `src/utils/<topic>.py` and use
`from utils.<topic> import ...`.

## Project structure

```
challenges/     solutions
state.json      answers and attempts, written only by the framework
src/aoc/        framework
src/utils/      helpers for solutions
tests/          tests, run with: uv run pytest
.aoc/           cooldown and unexpected AoC replies (not in git)
```

## Files that are not in git

AoC asks people not to redistribute puzzle texts and inputs, so they are ignored. In a fresh clone:

- `aoc init -y YEAR -d DAY` restores the puzzle texts and the input.
- `aoc run` downloads a missing input by itself.
- Examples have to be pasted into `testdata.txt` again. `aoc run --test` creates the file.
