<!-- SPDX-License-Identifier: MIT -->
# Parts and machines: which chips are in scope, and where they ran

> Moved whole from the README on 2026-12-22 (its "Scope" and "Where these chips ran" sections, as
> they stood at commit `f25d562`); only the link targets changed. The file and line references
> are to MAME's source at the `mame0285` tag.

## Scope

| Part | What differs | Here |
| --- | --- | --- |
| **MC6800** | The 1974 original; external clock, no on-chip RAM | in scope |
| **MC6802** | Adds an on-chip ÷4 oscillator and 128 bytes of RAM | in scope — **identical instruction set and cycle counts** |
| **MC6808** | MC6802 without the RAM | in scope — identical |
| **MC6801 / MC6803** | Superset: the 16-bit **D** accumulator and eleven new mnemonics — `ABX`, `ADDD`, `ASLD`, `BRN`, `LDD`, `LSRD`, `MUL`, `PSHX`, `PULX`, `STD`, `SUBD`, plus `JSR` direct — and **72 shared opcodes that run faster** (three `CPX` forms run slower). The 6801 also carries an on-chip timer, an SCI and four I/O ports | instruction set and cycle counts in scope; **the timer, SCI and ports belong to the host, not the core** |
| HD6301 / HD63701 / HD6303 | Hitachi supersets: `XGDX`, `SLP`, `AIM`/`OIM`/`EIM`/`TIM`, an illegal-opcode trap through `$FFEE` | **out of scope**, noted |
| NSC8105 / MS2010-A | An unlicensed clone with a **scrambled opcode map** | **out of scope**, noted |
| **MC6805**, **MC6809** | Different cores despite the family name; the 6809 is binary-incompatible and has a repository of its own | **out of scope** |

[docs/start-here.md](start-here.md) has the full comparison and the
complete opcode table for both instruction sets.

## Where these chips ran

Verified against MAME's drivers at the `mame0285` tag rather than from memory,
which corrected three things the brief for this repository assumed:

- **Williams** — the arcade sound board of Defender, Stargate, Robotron: 2084,
  Joust, Bubbles, Splat!, Sinistar and Blaster is an **MC6808** (not a 6800)
  fed the whole 3.579545 MHz crystal, dividing on-chip to **894,886 Hz**
  (`src/mame/midway/williams.cpp:1539`). Sinistar's cockpit and Blaster carry
  two of them. The later `williams2` boards run theirs at 1.000 MHz. The
  6809 is the main CPU on all of them.
- **Atari** — the largest group of boards where a 6800 is the *whole* machine:
  Drag Race, Fire Truck, Orbit, Sky Diver, Destroyer, Sprint 8, Tank 8, Triple
  Hunt, Poolshark, Cannonball (`src/mame/atari/*.cpp`), 756 kHz to 1.008 MHz.
- **Taito** — Field Goal's main CPU is an MC6800 (`taito/fgoal.cpp:538`) and
  the Qix sound board an MC6802 at 921,600 Hz (`taito/qix_a.cpp:147`); Bubble
  Bobble and Kiki KaiKai use an **M6801U4** as their protection MCU.
- **Irem** — the M52/M62 sound boards (Moon Patrol, Kung-Fu Master and
  relatives) are **MC6803** at 894,886 Hz, "verified on pcb"
  (`irem/irem.cpp:403,469,503`).
- **Seibu / Technos / Konami / Zaccaria / Nichibutsu** — Knuckle Joe's sound
  CPU is an MC6803 (`seibu/kncljoe.cpp:535`); Double Dragon's sub-CPU is an
  HD63701Y0 with bootlegs substituting an M6803 (`technos/ddragon.cpp:948,1002`); the
  Hyper Olympic bootleg ADPCM board is an MC6802 (`konami/trackfld.cpp:1050`);
  Zaccaria's sound board carries **two** MC6802s (`zaccaria/zaccaria_a.cpp:232,430`);
  Nichibutsu's Seicross, Tube Panic and mahjong boards use the NSC8105 clone.
- **Pinball, in enormous quantity** — Williams System 3-11, Bally, Stern,
  Gottlieb's competitors, Atari, Zaccaria, Hankin and others, across
  `src/mame/pinball/*.cpp` and `src/mame/shared/{williamssound,ballysound}.cpp`.
- **Gottlieb and Exidy do *not* use this family.** Gottlieb's arcade hardware
  is an Intel 8088 (`gottlieb/gottlieb.cpp:2168`) plus 6502-family sound boards
  (`shared/gottlieb_a.cpp:135` `M6503`, and `M6502` throughout), and Gottlieb's
  System 80 pinballs are 6502 (`pinball/gts80.cpp:510`). Every Exidy driver is
  6502, Z80 or 6809 — `exidy.cpp:1511` and `circus.cpp:361` and
  `carpolo.cpp:228` are `M6502`, `victory.cpp:219` is `Z80`, `exidy440.cpp:999`
  is `MC6809E` — and a grep for `M6800`/`M6802`/`M6803`/`M6808` across every
  file in `src/mame/exidy/` returns **zero** matches.

[docs/timing.md](timing.md) has the clocks with their source lines.

