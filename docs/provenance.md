<!-- SPDX-License-Identifier: MIT -->
# Provenance

Audited 2026-11-13 (provenance audit, wave 1) at `258e684` on `main`, all branches, tags
and history included. No GPL source was opened for this audit.

## Summary

| Verdict | Count |
| --- | --- |
| clean | 12 (the rows below, counted 2026-12-23) |
| cite | 0 (3 rows until 2026-12-23) |
| rewrite | 0 |
| unclear | 0 |

2026-11-21: the two **unclear** harness rows are settled (below): the harnesses left the
repository and its history.

## The code

| Part | Where its behaviour came from | Licence of the source | Verdict |
| --- | --- | --- | --- |
| Documented instructions, flags, DAA, cycles, interrupts (`_alu.py`, `_loads.py`, `_branches.py`, `_index.py`, `_shifts.py`, `_stack.py`, `_interrupts.py`, `_dispatch.py`, `_core.py`) | Motorola M68PRM and M6801RM (Appendix A tables, via `scripts/extract_manual_tables.py` into `tests/datasheet.py`); undefined-flag choices "as MAME does" | Motorola manuals (facts); MAME m6800 files BSD-3-Clause | clean |
| `_undocumented.py` `"measured"` policy, HCF | Wheeler 1977 article and Doc TB's 2019 hardware measurement | facts from hardware, cited | clean |
| `_undocumented.py` `MAME_AS_INSTRUCTION`, `MAME_ILLEGAL_LENGTH`, `MAME_ILLEGAL_CYCLES`, and their use in `disasm.py` | Read out of MAME 0.285 `m6800_insn[]`, `m6803_insn[]`, `cycles_6800[]`, `cycles_6803[]` (`m6800.cpp`, `m6801.cpp`) | BSD-3-Clause, copyright Aaron Giles | clean since 2026-12-23: the licence and holder are named beside the tables, and the notice with the licence text is [NOTICE.md](../NOTICE.md), which the wheel carries (was **cite**) |
| `scripts/m6803_board.py`, `scripts/williams_board.py` (+ `williams_debug.py`, `williams_sound.py`, `m6803_debug.py`) | Timer and PIA behaviour read from MAME 0.285 `m6801.cpp`, `6821pia.cpp`, `midway/williams*.cpp`, `pinball/by6803.cpp`, with line references | all BSD-3-Clause (headers read again at tag `mame0285` on 2026-12-23: Aaron Giles; Aaron Giles, Nathan Woods; Aaron Giles; Robbbert) | clean since 2026-12-23: licence and holders named in the docstrings of the two boards, text in [NOTICE.md](../NOTICE.md) (was **cite**) |
| `scripts/crosscheck/sim68xx_harness.c`, `scripts/crosscheck/sim68xx.py` | A C harness written against sim68xx's headers and internals (`defs.h`, `chip.h`, `reg_set*`, `ireg_start`, `instr_exec`, a `board_install` stub) and linked with its objects; the docstring also reports the contents of sim68xx's `optab.c` | sim68xx GPL-2.0 (Arne Riiber, Felix Erckenbrecht) | **clean** (2026-11-21). The core is not derived from it (three-way diff, differences settled by the manuals). `sim68xx_harness.c`, linked with sim68xx, is a GPL tool: it left this repository and its history on 2026-11-21 (the author's ruling 4 of 2026-11-20) and is kept with the family's other GPL tools; since 2026-11-24 it is in the GPL-2.0-only `emu-tools-gpl2` (the sim68xx files it links carry no "or later" grant), and `sim68xx.py` (MIT) finds it at `$EMU_TOOLS_GPL2/tools/sim68xx/sim68xx_harness.c` (one variable per tool repository, emu-tools `docs/contract.md` section 5; the old `M6800_GPL_TOOLS` is retired), builds it and runs it as a closed box |
| `scripts/crosscheck/n6800_harness.py`, `n6800.py`, `functional_test_n6800.py` | Imports Robert Baruch's n6800 nMigen model, subclasses its `alu8.ALU8` and patches `core` internals | n6800 GPL-3.0 | **clean** (2026-11-21), as above: `n6800_harness.py` imports and subclasses GPL code, so it is a GPL tool; it left this repository and its history on 2026-11-21. `n6800.py` and `functional_test_n6800.py` (MIT) run it as a separate program, found at `$EMU_TOOLS_GPL/tools/m6800-python/n6800_harness.py` (since 2026-11-24; before, through `M6800_GPL_TOOLS`) |
| `validation/functional_test*.asm`, `.bin`, `.s19`, `scripts/gen_functional_test.py`, `scripts/asm6800.py` | Own; "in the spirit of" Klaus Dormann's 6502 test (shape only, no code); expected values from the manual formulas | MIT (own) | clean |
| `examples/conformance/*`, `conformance.py` | Own | n/a | clean |
| `scripts/dump_mame_tables.py`, `fetch_mame_source.py`, `mame_corpus.py`, `compare_mame_corpus.py`, `replay_trace.py`, `mame_trace.*`, `williams_capture.lua` | Tools reading MAME's BSD-3 m6800 files (fetched to `reference/`, not committed) or running MAME as a detector | BSD-3-Clause (recorded in `docs/validation.md`) | clean |
| `disasm.py`, `debug.py`, `trace.py`, `console.py`, `state.py`, `cpu.py`, `benchmarks/`, `examples/minimal_host.py` | Own | n/a | clean |
| Docs quoting MAME (`docs/timing.md`: a comment, four driver lines and a code expression; `docs/start-here.md`: a `6800ops.hxx` comment) | MAME 0.285 | BSD-3-Clause, Aaron Giles | clean since 2026-12-23: licence and holder named beside each quote (was **cite**) |
| Tests | Own, from the manuals; `tests/vectors/` (MAME-generated corpus) is git-ignored | n/a | clean |

## provenance_check.py run

`provenance_check.py --repo m6800-python --reference m6800-python/reference/mame0285`
(the six BSD-3 MAME files): 5 pairs, all in docs: the quoted MAME comments and one code
expression listed above, and one row of a table. No hit in `src/`.
Not run against sim68xx or n6800 (GPL).

## History

No file was ever deleted. The sim68xx and n6800 harnesses arrived in `836f67c` ("Cross-check
the core against sim68xx and the n6800 RTL model") and are in tags `v0.1.0` (`3d89784`, 4
crosscheck files) and `v0.2.0` (`d01b3a5`, 5 files), and in the GitHub release `v0.2.0`'s
source archives (no uploaded assets; not on PyPI). The repository is public. They were
**unclear**, not tainted core code. The history rewrite of 2026-11-21 (wave D of the
family's history clean-up) removed `sim68xx_harness.c` and `n6800_harness.py` from every
commit, so the re-pointed tags `v0.1.0` and `v0.2.0` no longer carry them.

Not provenance, recorded for a history clean-up: commits `36a488a`, `16d32d0`, `5a0c775`,
`8adae1d`, `d61f339`, `aa2ae4d` (2026-09-12..18) wrote machine paths naming a ROM mirror;
`d7440ca` (2026-10-04) removed them, before either tag. The 2026-11-21 rewrite replaced
those paths with `$MAME_ROMPATH` and `~/mame-master` in every commit (and in
`docs/handoff-brief.md`, which still named machine paths of sibling checkouts), and mapped the
owner's full name, once in the author fields of 13 commits and in two taggers, to the handle
`alewman`. Commit hashes older than the rewrite changed with it.

## n6800 and sim68xx trees moved out (2026-12-03, licence cleanup wave 2)

The author approved the licence cleanup on 2026-12-03. An MIT repository never fetches, keeps or
builds closed-box source (CLAUDE.md). The git-ignored `third_party/` held n6800's checkout
(GPL-3.0 RTL), its Python 3.9 venv, sim68xx's checkout and build (GPL-2.0-only by the
no-grant rule) and the harness binary linked from it. All four moved, unopened, to
a private backup outside this repository (its `licence-moveout-2026-12-03` folder). Nothing there was ever
tracked. The rung 5 drivers (`scripts/crosscheck/n6800.py`, `functional_test_n6800.py`,
`sim68xx.py`) now find n6800 and its venv under `$EMU_TOOLS_GPL/tools/m6800-python/`
(`upstream/n6800`, `build/n6800-venv`, beside `n6800_harness.py`; n6800 is GPL-3.0, so it
belongs with the GPL-3.0-or-later tools), and sim68xx and the built harness under
`$EMU_TOOLS_GPL2/tools/sim68xx/` (`upstream/sim68xx`, `build/sim68xx-harness`). n6800.py's
docstring gives the recipe there instead of a clone into `third_party/`. Without the
variables or the checkouts the drivers exit with status 3 and a message naming the variable
and the path. Rung 5 was not rerun for the move; its recorded results stand as before.

## Owed

- SPDX headers: `scripts/mame_trace.lua`, `scripts/williams_capture.lua` and
  `pyproject.toml` have none.

2026-12-23: the **cite** items are done ([NOTICE.md](../NOTICE.md) and the lines above). The
entry that follows is the state one day earlier.

2026-12-22 (documentation pass, checked at `f25d562`): the SPDX headers were added in
`bd15987` (2026-12-02) to every code, test, script and workflow file except
`scripts/mame_trace.lua`, `scripts/williams_capture.lua` and `pyproject.toml`, which still
have none. The **cite** items are still owed: no BSD-3-Clause notice stands beside the
tables in `src/m6800_python/_undocumented.py`, beside the MAME line references in the
example boards, or beside the quotes in `docs/timing.md` and `docs/start-here.md`. The
README's credits name MAME's licence and copyright holders, which is not the notice the
audit asks for. The summary table above still counts 4 **cite**.

2026-12-22: on this page a machine path was replaced by "a private backup outside this
repository", a quoted path prefix by "machine paths", and the owner's given name by "the
author"; nothing else changed. `docs/handoff-brief.md` and `docs/handoff-polish.md` had their
machine paths replaced the same day.
