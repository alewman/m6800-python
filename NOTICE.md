<!-- SPDX-License-Identifier: MIT -->
# Notices

m6800-python is MIT licensed ([LICENSE](LICENSE)). One part of the package was read out of
MAME, and the example boards and two documents cite or quote it. MAME's files are not
included. Each file named here carries `license:BSD-3-Clause` and the `copyright-holders:`
line given (read at tag `mame0285`).

| Here | From MAME 0.285 | Copyright holders |
| --- | --- | --- |
| `src/m6800_python/_undocumented.py`: the tables `MAME_AS_INSTRUCTION`, `MAME_ILLEGAL_LENGTH` and `MAME_ILLEGAL_CYCLES` (used by `disasm.py` too) | `src/devices/cpu/m6800/m6800.cpp`, `m6801.cpp`: `m6800_insn[]`, `m6803_insn[]`, `cycles_6800[]`, `cycles_6803[]` | Aaron Giles |
| `scripts/m6803_board.py`: the on-chip timer, written from what these files do, with line references | `src/devices/cpu/m6800/m6801.cpp`; `src/mame/pinball/by6803.cpp` for the machine | Aaron Giles; Robbbert |
| `scripts/williams_board.py`: the PIA and the memory map, written from what these files do | `src/devices/machine/6821pia.cpp`; `src/mame/midway/williams.cpp` for the machine | Aaron Giles, Nathan Woods; Aaron Giles |
| `docs/timing.md`, `docs/start-here.md`: short quotations, marked where they stand | `m6800.cpp`, `m6800.h`, `m6801.cpp`, `6800ops.hxx`; `src/mame/midway/williams.cpp` | Aaron Giles |

The licence of those files:

    Copyright (c) the copyright holders named above (MAME, https://www.mamedev.org)

    Redistribution and use in source and binary forms, with or without modification, are
    permitted provided that the following conditions are met:

    1. Redistributions of source code must retain the above copyright notice, this list of
       conditions and the following disclaimer.
    2. Redistributions in binary form must reproduce the above copyright notice, this list of
       conditions and the following disclaimer in the documentation and/or other materials
       provided with the distribution.
    3. Neither the name of the copyright holder nor the names of its contributors may be used
       to endorse or promote products derived from this software without specific prior
       written permission.

    THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND ANY
    EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF
    MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE
    COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL,
    EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
    SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION)
    HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR
    TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
    SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
