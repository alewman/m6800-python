<!-- SPDX-License-Identifier: MIT -->
# Status

Every rung, its command, its count, and the commit and date it was measured (charter
methodology, "Documents"). Tier: `x-python`, the reference Motorola MC6800 / MC6801 / MC6803
core. The numbers are taken from [validation.md](validation.md) ("The record so far") and the
README as they stand; this file re-measures nothing except the quick suite (the "today" row).

**The commits.** The record is dated 2026-09-18 and names no commit; `git diff v0.2.0 HEAD -- src`
is empty, so the core main has today is the core released as v0.2.0 (`3eec0b4`, 2026-10-07).
The judge is the Motorola manuals (DOC); MAME, sim68xx and n6800 are emulators, tier
emulator-derived (detectors); the undocumented set rests on two published silicon measurements
(1977, 2019). Nothing here was verified against silicon by this project.

## Rungs

| Rung | Command | Count | Commit, date |
| --- | --- | --- | --- |
| Quick suite, today | `pytest -q` | 1,028 passed, 13 deselected (slow); CPython 3.14.4 | `bd15987` (the SPDX headers), 2026-12-02 |
| 0. Read the manuals | `scripts/extract_manual_tables.py` | 197 + 220 opcodes extracted from Appendix A | 2026-09-18 (record) |
| 1. Per-opcode tests from the manuals (DOC) | `pytest -q` | 847 core tests (911 with the tooling): cycles, length and stated flags of every opcode; `*` flags against the Boolean formulae; all 1,024 `DAA` inputs | 2026-09-18 (record); in the quick suite since |
| 2. Generated MAME 0.285 single-step corpus | `scripts/mame_corpus.py generate`; `scripts/compare_mame_corpus.py` | 512,000 cases: 508,974 exact, 3,026 explained (CC bits 7-6 after `TAP`/`RTI`, the core follows the manual), 0 unexplained | 2026-09-18 (record); weekly in the Oracles workflow |
| 3. Real code replayed against MAME, five games | `scripts/replay_trace.py GAME`; `pytest -m slow` | 17.6 million instructions; every register, bus access, cycle total and interrupt entry agrees | 2026-09-18 (record); not re-measured since |
| 4. Williams sound board (Robotron) on the core | `scripts/williams_sound.py` | 199,423 PIA writes and 199,418 DAC bytes identical to MAME's, within 3 cycles | 2026-09-18 (record); not re-measured since |
| 5. Independent emulators (closed boxes: `$EMU_TOOLS_GPL2`, `$EMU_TOOLS_GPL`) | `scripts/crosscheck/sim68xx.py`; `scripts/crosscheck/n6800.py` | sim68xx: 195,617 of 197,000 agree three ways (the rest sim68xx alone off); n6800: 173 of 197 opcodes agree on every case; each difference settled by the manual in the core's favour | 2026-09-18 (record); not re-measured since |
| 6. The undocumented set (two silicon measurements) | `pytest -q` | HCF family halts; Wheeler's `$14` and store-immediates and Doc TB's `$15` under `undocumented="measured"` | in the quick suite |
| A real MC6803 host: the on-chip timer raising its own interrupts (Escape from the Lost World) | `pytest -m slow` (`test_m6803_board_matches_mame`) | full agreement with MAME 0.285, all 6,241 output-compare interrupts | v0.2.0 (`3eec0b4`), 2026-10-07; not re-measured since |
| The self-checking functional test | `pytest tests/test_functional_test.py` | reaches `DONE` with A = `$AA` on M6800 and M6803 (the 6801 extension on M6803); sources assemble to the committed binaries | in the quick suite |
