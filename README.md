<!-- SPDX-License-Identifier: MIT -->
# m6800-python

> **Lineage:** **m6800-python** → (m6800-rust, not built) · fixes start in m6800-python and flow
> down by merges · [family charter](https://github.com/alewman/emulator-lineage/blob/main/docs/charter.md)

[![CI](https://github.com/alewman/m6800-python/actions/workflows/ci.yml/badge.svg)](https://github.com/alewman/m6800-python/actions/workflows/ci.yml)
[![Oracles](https://github.com/alewman/m6800-python/actions/workflows/oracles.yml/badge.svg)](https://github.com/alewman/m6800-python/actions/workflows/oracles.yml)

The Motorola MC6800 (1974) is the 8-bit processor of the SWTPC 6800 and Altair 680 computers and
of Atari's mid-1970s arcade boards; as the MC6808 it is the sound processor behind Defender and
Robotron, and its MC6801/MC6803 successors ran sound boards, protection chips and a great many
pinball machines. This repository is that family of processors written in plain Python as a
reference: each instruction is one ordinary method whose docstring cites the page of Motorola's
manual its rule comes from. It is written to be read and checked, not to be fast.

**Choose this repository** to learn how the 6800 works, to step through a 6800 or 6803 program
in a debugger, or to build a machine around one in Python. There is no Rust version. The MC6809
cannot run 6800 programs and is not here; neither are Hitachi's HD6301/HD6303 supersets or the
unrelated MC68000 ([m68000-python](https://github.com/alewman/m68000-python)).

## What works, and what does not

**Works.** Every documented instruction of the MC6800, MC6802 and MC6808 (one instruction set,
197 opcodes) and of the MC6801/MC6803 (220 opcodes: eleven new instructions, a multiply and
16-bit arithmetic among them), with the cycle counts the manuals print, and reset, NMI, IRQ, SWI
and WAI. An opcode Motorola never assigned raises an error unless the host asks for one of two
other policies. Around the core sit a disassembler, a debugger, saved state, a trace format,
and a kit for showing that another core is the same CPU. Version 0.2.0; not on PyPI.

**Not here.** The cycles in which the real chip reads data it then ignores: `step()` returns the
manual's cycle count but calls the host only for the reads and writes that matter. The MC6801's
on-chip timer, serial port and I/O ports belong to the host (`scripts/` has two example hosts).
Nothing finer than a whole instruction is modelled, and no complete board or computer.

**Not known.** Nothing here was checked against a real chip by this project, and for this
family almost nothing can be: no captured test corpus, instruction exerciser or bus-decoder
project exists for it (searched 2026-09-12). The judge is Motorola's manuals; every other check
is agreement with another emulator, which can find a disagreement but cannot say who is right.
The only measurements of real chips are two published articles covering eleven undocumented
opcodes between them. Still open: whether the MC6800's `TAP` holds off an interrupt as the
6801's does (the core assumes so), and what a real chip does with about 50 unassigned opcodes.
[Owners of real hardware can help](docs/hardware-owners.md): there is a test program to run.

## A short example

Python 3.11 or newer (CPython or PyPy), no dependencies.

```console
git clone https://github.com/alewman/m6800-python
cd m6800-python
python -m venv .venv && . .venv/bin/activate
python -m pip install -e '.[dev]'
```

```python
from m6800_python import M6800  # also M6802, M6808 (the same), M6803, M6801

memory = bytearray(0x10000)
memory[0xFFFE:0x10000] = b"\x10\x00"  # the reset vector: start at $1000
memory[0x1000:0x1003] = bytes((0x86, 0x2A, 0x4C))  # LDAA #$2A; INCA
cpu = M6800(memory.__getitem__, memory.__setitem__)  # read_byte, write_byte
cpu.reset()
assert cpu.step() == 2  # one instruction; returns the cycles it took
assert cpu.step() == 2
assert (cpu.A, cpu.PC) == (0x2B, 0x1003)
```

The host owns the memory and passes it in as two functions; `step()` runs one instruction or
one interrupt entry. Registers are plain attributes (`A`, `B`, `X`, `SP`, `PC`, `CC`), and
`cpu.irq` is a level the host holds. `examples/minimal_host.py` adds the disassembler and the
debugger; `python -m m6800_python --load FILE@ADDRESS --reset` steps a binary at a prompt.

## How it is tested, and what each test proves

A test is only as good as the place its expected answers came from, so each is named with it.

| Test | Its answers came from | Passing shows | It cannot show |
| --- | --- | --- | --- |
| The quick suite's per-opcode tests | Motorola's manuals: the opcode tables, the printed flag formulae, the `DAA` table | every documented opcode has the manual's length, cycles and flags; all 1,024 `DAA` inputs | that the manuals describe the chip; anything they call undefined |
| A generated corpus, 256,000 one-instruction cases for each part | MAME 0.285's own 6800 code (another emulator), built from pinned sources | 508,974 of 512,000 agree on registers, memory, cycles and bus accesses; the other 3,026 are one difference where the core follows the manual | that either matches the chip |
| Five recorded programs replayed: four arcade and pinball games and one protection chip, 17,595,848 instructions | MAME 0.285, logged while it ran them | registers before every instruction, every write, cycle totals and interrupt entries agree with MAME | the same; `LSRD` and `ASLD` never occur in them |
| Robotron's sound board built on the core | MAME 0.285's record of the same board | all 199,423 writes to its I/O chip match MAME's, each within 3 cycles | that the board sounds like the real one |
| Two more emulators, sim68xx and the n6800 logic model, on 197,000 cases | those emulators, run as separate programs | 195,617 and 173,527 cases agree; where they differ, the manual sides with the core each time | cycles (sim68xx); the 6801 additions |
| The undocumented opcodes | two published measurements of real MC6800s (1977, 2019) | the code does what the articles report for eleven opcodes | the other unassigned opcodes; their cycle counts |
| `validation/functional_test.asm`, a 6800 program that checks itself | the manuals' formulae | one case for each of 118 mnemonics passes on this core, and on sim68xx | anything about a real chip until someone runs it on one |

Results: the quick suite is 1,049 tests (1,047 and 2 skipped before the corpus is generated).
It passes on CPython and PyPy (2026-12-23). The corpus comparison, the five replays and the
boards were rerun on 2026-12-22 at commit `f25d562` on CPython 3.14.4 and pass. The two extra
emulators were last run on 2026-09-18, before two small fixes to the core (2026-10-04). To see
whether the tests can fail, `scripts/seeded_faults.py` puts 116 faults into a copy of the core,
one at a time: the quick suite caught 99 at first and, with tests added for the other 17,
catches all of them. [docs/status.md](docs/status.md) has every command, count, commit and
date; [docs/validation.md](docs/validation.md) the detail.

```console
python -m pytest -q                       # the quick suite, about 12 s
python scripts/fetch_mame_source.py       # MAME 0.285's six 6800 files, hash-checked
python scripts/mame_corpus.py generate    # the corpus; needs a C++ compiler
python scripts/compare_mame_corpus.py     # the corpus comparison, about 10 s
ROMPATH=... python -m pytest -m slow      # the replays and boards; needs MAME's traces and ROM sets
```

Continuous integration runs the quick suite on CPython 3.11 to 3.14 and PyPy 3.11 on every
push, and the corpus comparison weekly. The rest runs only on a developer's machine: it needs
MAME 0.285 and ROM sets (never committed; read from the directory `$ROMPATH` names) or GPL tools.

## Where it sits in the family

This is one of a family of emulators that keeps three versions of each part. The Python one
(this) is the specification, where hardware behaviour is defined and corrected; a Rust one
transcribes it line by line and must match it on every bus cycle; a fast one makes that faster
without changing a cycle. For the 6800 only the Python version exists, and nothing in the
family depends on it at a fixed commit yet. If a Rust version is built, a bug found there will
be reported here, fixed here, and carried down by merges. All cores in the family have the same
shape (the host passes its bus in, `step()` returns cycles, the same debugger and trace
format), first set by [z80-python](https://github.com/alewman/z80-python).

## More to read

- [Start here](docs/start-here.md): the registers, the addressing modes, the complete
  instruction table for both instruction sets, interrupts, and how to embed the core.
- [Validation](docs/validation.md), [status](docs/status.md) and
  [provenance](docs/provenance.md): what is checked, the counts, where each part came from.
- [Parts and machines](docs/parts-and-machines.md): the chips in scope and the boards they ran.
- [Timing](docs/timing.md), [undocumented behaviour](docs/undocumented-behavior.md),
  [MAME as a trace source](docs/mame-oracle.md), [debug sessions](docs/debug-session.md),
  [disassembly](docs/disassembly.md), [CPU state](docs/cpu-state.md),
  [trace schema](docs/trace-schema.md), [conformance](docs/conformance.md) (showing another
  core is this one), [API stability](docs/api-stability.md) (what may still change).
- [docs/README.md](docs/README.md): the index, the scripts, the two original briefs (history).
  [CHANGELOG.md](CHANGELOG.md), [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence and credits

MIT (see [LICENSE](LICENSE)). Cited documents, MAME's source and any external test material
keep their own licences and are not bundled; nothing the scripts fetch or produce is committed.

The behaviour comes from Motorola's *M6800 Programming Reference Manual* (M68PRM), *MC6800
Microcomputer System Design Data* (MCSDD), *MC6801 Reference Manual* (M6801RM) and *M6800
Microprocessor Applications Manual* (APPS). The undocumented opcodes come from Gerry Wheeler,
"Undocumented M6800 Instructions", *BYTE*, December 1977, and Doc TB's 2019 measurement of an
MC6800P at x86.fr. MAME 0.285's 6800 core (BSD-3-Clause, copyright Aaron Giles) is the emulator
the corpus and the replays compare against; the `undocumented="mame"` tables were read out of
it, and the example boards cite MAME's device and driver files (BSD-3-Clause: Aaron Giles;
Aaron Giles and Nathan Woods; Robbbert). sim68xx (GPL-2.0, Arne Riiber and Felix Erckenbrecht)
and Robert Baruch's n6800 (GPL-3.0) are only run, as separate programs; their source and the
harnesses that drive them are GPL tools kept outside this repository. The functional test is
this project's own, in the spirit of Klaus Dormann's 6502 test (shape only, no code).
[NOTICE.md](NOTICE.md) carries MAME's notice and licence text;
[docs/provenance.md](docs/provenance.md) has the full record.
