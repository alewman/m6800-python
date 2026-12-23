<!-- SPDX-License-Identifier: MIT -->
# Hardware owners: help give this family its first hardware-corrected oracle

> Moved whole from the README on 2026-12-22 (its "Hardware owners" section, as it stood at commit
> `f25d562`); only the heading level and the link targets changed. "Oracles" in the last
> paragraph is now [validation.md](validation.md), "Inventory". As of 2026-12-22 no report from
> real hardware has been recorded in this repository.

If you have a working MEK6800D2, SWTPC 6800, Altair 680, or anything else
built around a real MC6800, MC6802, MC6808, MC6801 or MC6803, this project
would like to hear from you. `validation/functional_test.asm` (assembled
sibling: `functional_test.bin`/`.s19`) runs on the MC6800 and its relatives;
`validation/functional_test_6801.asm` adds the eleven instructions the
MC6801/6803 add. Burn or load the `.bin`/`.s19` at an address your board's
RAM map allows (edit the `ORIGIN` and `SCRATCH` constants at the top of the
`.asm` and reassemble with `python scripts/asm6800.py` if your low page is
used for something else), run it from reset, and see where it ends up:

- **Landed in a tight loop with A = `$AA`**: every check this program knows
  how to make passed. Please say so — which board, which chip (the part
  number on the ceramic, if you can read it), and that it reached success —
  even a one-line report is useful, since no one has ever run anything like
  this on real 6800-family silicon before.
- **Landed anywhere else**: that address is the evidence. Every failing
  check has its own address — a tight `BRA` to itself — so the program
  counter alone says which one, no debugger needed; a few boards' monitor
  ROMs can just print it. Report the address (and, if you can get it, the
  value in A) along with the board and chip. This would be the first
  hardware-measured divergence this family has ever had from the manuals,
  and it is exactly the kind of result [validation.md](validation.md)
  is written to receive.

Nobody has checked this family against real silicon before beyond a handful
of undocumented opcodes (see "Oracles" above); a single report either way
is new information.

