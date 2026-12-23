<!-- SPDX-License-Identifier: MIT -->
# Status

Every check, its command, its count, and the commit and date it was measured (charter
methodology, "Documents"). This is the Python specification of the Motorola MC6800 / MC6801 /
MC6803 core; no Rust version exists. What each check compares, and what it cannot see, is in
[validation.md](validation.md).

**The commits.** `main` is `f25d562` (2026-12-07). The release is v0.2.0 (`3eec0b4`,
2026-10-07). `git diff v0.2.0 f25d562 -- src` is 19 added lines, one SPDX licence header in each
of the 19 files and nothing else, so the core on `main` is the core released as v0.2.0. Since
the release, `tests/` and `scripts/` changed by licence headers, by where the two GPL harnesses
are found (`$EMU_TOOLS_GPL`, `$EMU_TOOLS_GPL2`), by the manuals' fetch addresses, and by the
firmware rule of 2026-12-07 (Bubble Bobble's protection chip is replayed but its ROM is no
longer disassembled).

**Who judges.** The judge is the Motorola manuals (DOC). MAME 0.285, sim68xx and n6800 are
emulators: they detect disagreement and decide nothing. The undocumented set rests on two
published measurements of real chips (1977, 2019). Nothing here was checked against a real chip
by this project.

## Checks

The rows marked 2026-12-22 were rerun for this document on CPython 3.14.4, on a shared Linux
machine, from a clean copy of `f25d562` in a new virtual environment, with the corpus, the
traces and the ROM sets recorded earlier.

| Check | Command | Count | Commit, date |
| --- | --- | --- | --- |
| Quick suite, no corpus | `python -m pytest -q` | 1,026 passed, 2 skipped (the corpus tests), 12 deselected (slow); 12 s | `f25d562`, 2026-12-22 |
| Quick suite, corpus generated | `python -m pytest -q` | 1,028 passed, 12 deselected; 33 s | `f25d562`, 2026-12-22 |
| Quick suite with the tests added on 2026-12-23, no corpus | `python -m pytest -q` | 1,047 passed, 2 skipped, 12 deselected, on CPython and on PyPy 3.11 | the commit that adds `scripts/seeded_faults.py`, 2026-12-23 |
| Can the quick suite fail? 116 faults in a copy of the core | `python scripts/seeded_faults.py` | 116 of 116 caught. The first run caught 99; the 17 others are what `tests/test_seeded_fault_holes.py` was written for. One process, about 25 minutes on a busy machine | the same commit, 2026-12-23 |
| Linters | `python -m ruff check .`; `python -m ruff format --check .` | clean; 84 files formatted | `f25d562`, 2026-12-22 |
| 0. Read the manuals | `scripts/extract_manual_tables.py` | 197 + 220 opcodes extracted from Appendix A | 2026-09-18 (validation.md's record; no commit named) |
| 1. Per-opcode tests from the manuals (DOC) | `python -m pytest -q` | in the quick suite: cycles, length and stated flags of every opcode; `*` flags against the Boolean formulae; all 1,024 `DAA` inputs. The record's own count was 847 tests on 2026-09-18 | `f25d562`, 2026-12-22 |
| 2. Generated MAME 0.285 single-step corpus | `scripts/mame_corpus.py generate`; `scripts/compare_mame_corpus.py` | 512,000 cases: 508,974 exact (MC6800 254,507, MC6803 254,467), 3,026 explained (CC bits 7-6 after `TAP`/`RTI`, the core follows the manual), 0 unexplained; 10 s | `f25d562`, 2026-12-22, on the corpus generated 2026-09-18; the Oracles workflow regenerates it weekly, last green 2026-12-21 |
| 3. Real code replayed against MAME, five programs | `scripts/replay_trace.py GAME`; `python -m pytest -m slow tests/test_replays.py` | 5 of 5 replays pass: every register, bus access, cycle total and interrupt entry agrees. The instruction counts (17,595,848 in all) are validation.md's; `dragrace` printed its 368,675 again | `f25d562`, 2026-12-22 |
| 4. Williams sound board (Robotron) on the core | `scripts/williams_sound.py`; `test_williams_board_matches_mame` | passes ("every PIA write agrees"); the counts, 199,423 PIA writes and 199,418 DAC bytes within 3 cycles, are validation.md's | `f25d562`, 2026-12-22 |
| The same board through the debugger | `python -m pytest -m slow tests/test_williams_debug.py` | 1 passed | `f25d562`, 2026-12-22 |
| The disassembler against MAME's, game code only | `python -m pytest -m slow tests/test_disasm_mame.py` | 4 of 4 games; 3,773 distinct instructions (Drag Race 820, Escape from the Lost World 1,952, Kid Niki 569, Knuckle Joe 432), counted for this document | `f25d562`, 2026-12-22 |
| 5. Independent emulators (closed boxes: `$EMU_TOOLS_GPL2`, `$EMU_TOOLS_GPL`) | `scripts/crosscheck/sim68xx.py`; `scripts/crosscheck/n6800.py` | sim68xx: 195,617 of 197,000 agree three ways (the rest sim68xx alone off); n6800: 173,527 of 197,000, 173 of 197 opcodes on every case; each difference settled by the manual in the core's favour | 2026-09-18 (record; no commit named); not rerun since |
| 6. The undocumented set (two measurements of real chips) | `python -m pytest -q` | in the quick suite: the HCF family halts; Wheeler's `$14` and store-immediates and Doc TB's `$15` under `undocumented="measured"` | `f25d562`, 2026-12-22 |
| A real MC6803 host: the on-chip timer raising its own interrupts (Escape from the Lost World) | `python -m pytest -m slow` (`test_m6803_board_matches_mame`) | passes; 2,271,980 instructions and all 6,241 output-compare interrupts are validation.md's counts of 2026-10-07 | `f25d562`, 2026-12-22 |
| The self-checking functional test, on the core | `python -m pytest tests/test_functional_test.py` | in the quick suite: reaches `DONE` with A = `$AA` on M6800 and M6803 (the 6801 extension on M6803); the sources assemble to the committed binaries | `f25d562`, 2026-12-22 |
| The functional test on sim68xx and n6800 | `scripts/crosscheck/functional_test_n6800.py` (n6800) | passes on sim68xx; n6800 agrees on 949 of 959 instruction boundaries, the 10 others its `TSX`/`TXS` difference | 2026-10-07 (validation.md); not rerun since |
| Speed | `python benchmarks/m6800_core_benchmark.py` | 3.0 to 4.5 million instructions a second on CPython 3.14.4, 45 to 82 million on PyPy 3.11.15, by workload | 2026-10-07 (validation.md, "Speed"), a shared machine at load 5; not rerun |

## What has not been rerun, and why that matters

- **Rung 5 predates two fixes to the core.** It was recorded on 2026-09-18. On 2026-10-04,
  `33184d1` changed `reset()` (it forgets the opcode history) and what `step()` leaves behind
  when an unassigned opcode raises. Neither touches what a documented instruction does from a
  given state, which is all rung 5 compares, but that is an argument, not a run. Rerunning needs
  the two GPL tool repositories and a Python 3.9 environment.
- **Rungs 2, 3 and 4 were rerun after those fixes**, on 2026-10-04 (`33184d1`'s commit message:
  12 replays and the Williams board pass; the corpus comparison reproduces validation.md's
  numbers) and again on 2026-12-22 (above).
- **The replays use traces recorded on 2026-09-18** from MAME 0.285; MAME was not run again.
- **Faults put in on purpose have only been judged by the quick suite.** What the corpus, the
  replays and the boards would notice has not been measured, and 116 chosen faults are a sample.
- **The functional test has never run on a real chip** ([hardware-owners.md](hardware-owners.md)).
- **PyPy** was not rerun on 2026-12-22; `f25d562`'s commit message records 1,028 passed on PyPy
  (2026-12-07), and continuous integration runs the quick suite on PyPy 3.11 on every push.

## Upstream and downstream

Nothing is upstream of this repository: behaviour is defined here. Nothing is downstream: there
is no m6800-rust, and no repository in the family depends on this one at a fixed commit
(the family's own table lists it as built, with no board needing a port yet). Nothing is waiting
to travel.

## Branches

`main` only, level with `origin/main` at `f25d562`. `docs-2026-12-22` is this documentation
pass, local until it is reviewed.

## Owed

- SPDX headers: done for code, tests, scripts and workflows in `bd15987` (2026-12-02), except
  `scripts/mame_trace.lua`, `scripts/williams_capture.lua` and `pyproject.toml`; the Markdown
  files not touched on 2026-12-22 have none either.
- A rerun of rung 5 on the current core (above).
- A run of the corpus comparison and the replays against the faults of
  `scripts/seeded_faults.py`: only the quick suite has been measured this way.
