#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Can the tests fail?  Break the core on purpose, one fault at a time, and see.

    python scripts/seeded_faults.py [--jobs N] [--only TEXT] [--timeout SECONDS]

Each fault is one textual change to a copy of ``src/m6800_python``: a rule of the
part broken the way a port or an edit might break it.  The quick suite
(``python -m pytest``, no corpus, no MAME, no ROM sets) runs against the copy, and
the test files with a failure are listed.  The unbroken copy is run first and must
pass.  The generated MAME corpus is used only if it is there, so the script asks
for it to be absent: what it measures is what continuous integration can see.

A fault no test notices is a hole in the tests, unless it cannot be noticed: then
it is in EQUIVALENT with the reason.  EXPECTED_MISSED names the holes known and not
filled; it is exact both ways, so a fault that starts being caught is reported too.

Exit status: 0 every fault caught, but for those two lists; 1 a fault missed that
is in neither list, or one of them caught; 2 nothing was measured (a fault's text is
not in its file exactly once, the unbroken copy fails, or a run gave no verdict).
"""

# The faults quote the source exactly, long lines and all.
# ruff: noqa: E501

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "src" / "m6800_python"
COPIED = ("tests", "scripts", "validation", "examples", "benchmarks", "docs")

#: (what is broken, file, the exact text, its replacement)
FAULTS: tuple[tuple[str, str, str, str], ...] = (
    # -- arithmetic and logic
    ("adds leave H alone", "_alu.py", "            cc |= H  #", "            cc |= 0  #"),
    (
        "H from bit 4",
        "_alu.py",
        "if (a ^ m ^ r) & 0x10:",
        "if (a ^ m ^ r) & 0x20:",
    ),
    (
        "8-bit add: V as a subtract's",
        "_alu.py",
        "if (a ^ r) & (m ^ r) & 0x80:",
        "if (a ^ m) & (a ^ r) & 0x80:",
    ),
    (
        "8-bit subtract: V as an add's",
        "_alu.py",
        "if (a ^ m) & (a ^ r) & 0x80:",
        "if (a ^ r) & (m ^ r) & 0x80:",
    ),
    (
        "8-bit subtract clears H",
        "_alu.py",
        "cc = self.CC & ~(N | Z | V | C)  # H is not affected",
        "cc = self.CC & ~(H | N | Z | V | C)  # H is not affected",
    ),
    (
        "ADDD: V from bit 7",
        "_alu.py",
        "if (a ^ r) & (m ^ r) & 0x8000:",
        "if (a ^ r) & (m ^ r) & 0x80:",
    ),
    (
        "ADDD clears H",
        "_alu.py",
        "cc = self.CC & ~(N | Z | V | C)  # ADDD leaves H alone",
        "cc = self.CC & ~(H | N | Z | V | C)  # ADDD leaves H alone",
    ),
    (
        "SUBD: V as an add's",
        "_alu.py",
        "if (a ^ m) & (a ^ r) & 0x8000:",
        "if (a ^ r) & (m ^ r) & 0x8000:",
    ),
    (
        "ADCB ignores the carry",
        "_alu.py",
        "self.B = self._add8(self.B, self.read_byte(ea), self._carry())",
        "self.B = self._add8(self.B, self.read_byte(ea), 0)",
    ),
    (
        "SBCA ignores the borrow",
        "_alu.py",
        "self.A = self._sub8(self.A, self.read_byte(ea), self._carry())",
        "self.A = self._sub8(self.A, self.read_byte(ea), 0)",
    ),
    ("SBA the other way round", "_alu.py", "self.A = self._sub8(self.A, self.B, 0)",
     "self.A = self._sub8(self.B, self.A, 0)"),
    (
        "CBA keeps the difference",
        "_alu.py",
        "        self._sub8(self.A, self.B, 0)\n",
        "        self.A = self._sub8(self.A, self.B, 0)\n",
    ),
    ("BITA keeps the result", "_alu.py", "        self._nz8_v0(self.A & self.read_byte(ea))",
     "        self.A &= self.read_byte(ea)\n        self._nz8_v0(self.A)"),
    ("CLR leaves C", "_alu.py", "(self.CC & ~(N | V | C)) | Z", "(self.CC & ~(N | V)) | Z"),
    ("COM leaves C", "_alu.py", "        self.CC |= C  # COM always", "        # COM always"),
    ("NEG: C as INC leaves it", "_alu.py", "        if value:\n            cc |= C",
     "        if value:\n            cc |= self.CC & C"),
    ("NEG: V at $7F", "_alu.py", "cc |= V  # 0 - $80", "cc |= 0  # 0 - $80"),
    ("INC: V a value late", "_alu.py", "if value == 0x7F:", "if value == 0x80:"),
    ("INC clears C", "_alu.py", "cc = self.CC & ~(N | Z | V)  # C is not affected (M68PRM p. A-40)",
     "cc = self.CC & ~(N | Z | V | C)"),
    ("DEC clears C", "_alu.py", "cc = self.CC & ~(N | Z | V)  # C is not affected (M68PRM p. A-36)",
     "cc = self.CC & ~(N | Z | V | C)"),
    ("TST leaves C", "_alu.py", "        self.CC &= ~C  # TST", "        # TST"),
    ("CLR does not read first", "_alu.py", "        self.read_byte(ea)\n        self.write_byte(ea, self._clr())",
     "        self.write_byte(ea, self._clr())"),
    ("DAA ignores H", "_alu.py", "if low > 0x09 or self.CC & H:", "if low > 0x09:"),
    ("DAA ignores C", "_alu.py", "if high > 0x90 or self.CC & C:", "if high > 0x90:"),
    ("DAA without the $9x and low digit row", "_alu.py", "if high > 0x80 and low > 0x09:",
     "if high > 0x90 and low > 0x09:"),
    ("DAA clears C", "_alu.py", "        cc = self.CC & ~(N | Z | V)\n        if r & 0x80:\n            cc |= N\n"
     "        if not r & 0xFF:", "        cc = self.CC & ~(N | Z | V | C)\n        if r & 0x80:\n            cc |= N\n"
     "        if not r & 0xFF:"),
    ("MUL signed in A", "_alu.py", "r = self.A * self.B",
     "r = ((self.A ^ 0x80) - 0x80) * self.B & 0xFFFF"),
    ("MUL: C from bit 15", "_alu.py", "(1 if r & 0x80 else 0)", "(1 if r & 0x8000 else 0)"),
    # -- loads, stores, transfers
    ("LDAB leaves V", "_loads.py", "        self.B = self.read_byte(ea)\n        self._nz8_v0(self.B)",
     "        self.B = self.read_byte(ea)\n        v = self.CC & 2\n        self._nz8_v0(self.B)\n"
     "        self.CC |= v"),
    ("STAB sets no flags", "_loads.py", "        self._nz8_v0(self.B)\n        self.write_byte(ea, self.B)",
     "        self.write_byte(ea, self.B)"),
    ("LDD: flags from A alone", "_loads.py", "        self._nz16_v0(d)\n\n    def _op_std",
     "        self._nz8_v0(self.A)\n\n    def _op_std"),
    ("TBA sets no flags", "_loads.py", "        self.A = self.B\n        self._nz8_v0(self.A)",
     "        self.A = self.B"),
    ("TAP copies bits 7-6", "_loads.py", "(self.A & 0x3F) | CC_FIXED", "self.A"),
    ("TAP does not delay an interrupt", "_loads.py", "        self._irq_inhibit = True\n", ""),
    # -- index register and stack pointer
    ("CPX on the MC6800 sets C", "_index.py", "    _CPX_SETS_CARRY = False", "    _CPX_SETS_CARRY = True"),
    ("CPX: Z from the high bytes", "_index.py", "if m == self.X:", "if rh == 0:"),
    ("CPX: N with the low byte's borrow", "_index.py", "rh = (xh - mh) & 0xFF",
     "rh = (self.X - m) >> 8 & 0xFF"),
    ("INX sets N", "_index.py", "        self.X = (self.X + 1) & 0xFFFF\n        self.CC = (self.CC | Z)"
     " if self.X == 0 else (self.CC & ~Z)", "        self.X = (self.X + 1) & 0xFFFF\n        self._nz16_v0(self.X)"),
    ("DEX does not wrap", "_index.py", "self.X = (self.X - 1) & 0xFFFF", "self.X = max(self.X - 1, 0)"),
    ("ABX with B signed", "_index.py", "(self.X + self.B) & 0xFFFF",
     "(self.X + ((self.B ^ 0x80) - 0x80)) & 0xFFFF"),
    ("TSX without the 1", "_index.py", "self.X = (self.SP + 1) & 0xFFFF", "self.X = self.SP"),
    ("TXS without the 1", "_index.py", "self.SP = (self.X - 1) & 0xFFFF", "self.SP = self.X"),
    # -- shifts
    ("ASR shifts in a zero", "_shifts.py", "(value >> 1) | (value & 0x80)", "value >> 1"),
    ("ROL shifts in a zero", "_shifts.py", "((value << 1) & 0xFF) | (self.CC & C)", "(value << 1) & 0xFF"),
    ("ROR shifts C into bit 6", "_shifts.py", "((self.CC & C) << 7)", "((self.CC & C) << 6)"),
    ("8-bit shifts: V always clear", "_shifts.py", "            cc |= V\n        self.CC = cc\n        return result",
     "            pass\n        self.CC = cc\n        return result"),
    ("16-bit shifts: V always clear", "_shifts.py", "            cc |= V\n        self.CC = cc\n        self.A",
     "            pass\n        self.CC = cc\n        self.A"),
    ("ASLD: C from bit 7", "_shifts.py", "d & 0x8000)", "d & 0x80)"),
    ("LSRD keeps bit 15", "_shifts.py", "self._shift_flags16(d >> 1,", "self._shift_flags16(d >> 1 | d & 0x8000,"),
    # -- branches, jumps, calls
    ("branch offsets unsigned", "_branches.py", "        if taken:\n            self.PC = (self.PC + offset -"
     " (0x100 if offset & 0x80 else 0)) & 0xFFFF", "        if taken:\n            self.PC = (self.PC + offset) & 0xFFFF"),
    ("branches do not wrap at 64K", "_branches.py", "        if taken:\n            self.PC = (self.PC + offset -"
     " (0x100 if offset & 0x80 else 0)) & 0xFFFF", "        if taken:\n            self.PC = self.PC + offset -"
     " (0x100 if offset & 0x80 else 0)"),
    ("BHI ignores Z", "_branches.py", "self._branch(not self.CC & (C | Z))", "self._branch(not self.CC & C)"),
    ("BLS ignores C", "_branches.py", "self._branch(bool(self.CC & (C | Z)))", "self._branch(bool(self.CC & Z))"),
    ("BGE as BPL", "_branches.py", "self._branch(not self._n_xor_v())", "self._branch(not self.CC & N)"),
    ("BGT ignores Z", "_branches.py", "self._branch(not (self.CC & Z or self._n_xor_v()))",
     "self._branch(not self._n_xor_v())"),
    ("BSR pushes the opcode's address", "_branches.py", "        self._push_word(self.PC)  # PCL first",
     "        self._push_word(self.PC - 2)  # PCL first"),
    ("JSR pushes one byte short", "_branches.py", "        self._push_word(self.PC)\n        self.PC = ea",
     "        self._push_word(self.PC - 1)\n        self.PC = ea"),
    # -- memory, addressing, stack
    ("indexed offsets signed", "_core.py", "return (self.X + self._fetch()) & 0xFFFF",
     "return (self.X + ((self._fetch() ^ 0x80) - 0x80)) & 0xFFFF"),
    ("indexed addresses do not wrap", "_core.py", "return (self.X + self._fetch()) & 0xFFFF",
     "return min(self.X + self._fetch(), 0xFFFF)"),
    ("word reads do not wrap", "_core.py", "(high << 8) | self.read_byte((address + 1) & 0xFFFF)",
     "(high << 8) | self.read_byte(min(address + 1, 0xFFFF))"),
    ("word writes do not wrap", "_core.py", "self.write_byte((address + 1) & 0xFFFF, value & 0xFF)",
     "self.write_byte(min(address + 1, 0xFFFF), value & 0xFF)"),
    ("words written low byte first", "_core.py",
     "        self.write_byte(address, (value >> 8) & 0xFF)\n        self.write_byte((address + 1) & 0xFFFF, value & 0xFF)",
     "        self.write_byte((address + 1) & 0xFFFF, value & 0xFF)\n        self.write_byte(address, (value >> 8) & 0xFF)"),
    ("the frame has B before A", "_core.py", "        self._push(self.A)\n        self._push(self.B)",
     "        self._push(self.B)\n        self._push(self.A)"),
    ("a push's SP does not wrap", "_core.py", "self.SP = (self.SP - 1) & 0xFFFF", "self.SP = max(self.SP - 1, 0)"),
    ("a pull's SP does not wrap", "_core.py", "self.SP = (self.SP + 1) & 0xFFFF",
     "self.SP = min(self.SP + 1, 0xFFFF)"),
    ("16-bit Z from the low byte", "_core.py", "        if value & 0x8000:\n            cc |= N\n        if not value:",
     "        if value & 0x8000:\n            cc |= N\n        if not value & 0xFF:"),
    # -- interrupts and reset
    ("IRQ through the SWI vector", "_interrupts.py", "VECTOR_IRQ = 0xFFF8", "VECTOR_IRQ = 0xFFFA"),
    ("interrupt entry costs 13", "_interrupts.py", "INTERRUPT_ENTRY_CYCLES = 12", "INTERRUPT_ENTRY_CYCLES = 13"),
    ("leaving WAI costs 5", "_interrupts.py", "WAI_EXIT_CYCLES = 4", "WAI_EXIT_CYCLES = 5"),
    ("interrupt entry leaves I", "_interrupts.py", "        self.CC |= I\n        self._irq_inhibit = False\n        self.PC",
     "        self._irq_inhibit = False\n        self.PC"),
    ("an NMI leaves the TAP delay armed", "_interrupts.py",
     "        self.CC |= I\n        self._irq_inhibit = False\n        self.PC", "        self.CC |= I\n        self.PC"),
    ("WAI's frame pushed twice", "_interrupts.py", "            cycles = self.WAI_EXIT_CYCLES",
     "            self._push_machine_state()\n            cycles = self.WAI_EXIT_CYCLES"),
    ("SWI leaves I", "_interrupts.py", "        self._push_machine_state()\n        self.CC |= I",
     "        self._push_machine_state()"),
    ("RTI: CC bits 7-6 as pulled", "_interrupts.py", "self.CC = self._pull() | CC_FIXED", "self.CC = self._pull()"),
    ("CLI never delays", "_interrupts.py", "            self._irq_inhibit = True\n", "            pass\n"),
    ("CLI delays even with I clear", "_interrupts.py", "if self.CC & I and (not", "if (not"),
    ("the MC6800's CLI always delays", "_interrupts.py", "    _CLI_DELAY_NEEDS_ODD_OPCODE = True",
     "    _CLI_DELAY_NEEDS_ODD_OPCODE = False"),
    ("the MC6800's CLI rule upside down", "_interrupts.py", "or self._previous_opcode & 1)",
     "or not self._previous_opcode & 1)"),
    ("reset leaves WAI on", "_interrupts.py", "        self.waiting = False\n        self.halted = False",
     "        self.halted = False"),
    ("reset leaves an NMI pending", "_interrupts.py", "        self._nmi_pending = False\n        self._nmi_previous",
     "        self._nmi_previous"),
    ("reset takes a held NMI line for an edge", "_interrupts.py", "        self._nmi_previous = self.nmi\n",
     "        self._nmi_previous = False\n"),
    ("reset leaves the TAP delay armed", "_interrupts.py",
     "        self._irq_inhibit = False\n        self._nmi_pending = False", "        self._nmi_pending = False"),
    ("reset clears X", "_interrupts.py", "        self.PC = self._read_word(VECTOR_RESET)",
     "        self.X = 0\n        self.PC = self._read_word(VECTOR_RESET)"),
    # -- step()
    ("NMI taken as a level", "cpu.py", "if self.nmi and not self._nmi_previous:", "if self.nmi:"),
    ("IRQ before NMI", "cpu.py", "        if self._nmi_pending:\n",
     "        if self._nmi_pending and not (self.irq and not self.CC & I):\n"),
    ("the delay lasts two instructions", "cpu.py",
     "        if self._irq_inhibit:\n            self._irq_inhibit = False\n",
     "        if self._irq_inhibit:\n            self._irq_inhibit = self._opcode != 0x01\n"),
    ("a trapped opcode stays in the history", "cpu.py",
     "            self._previous_opcode, self._opcode = previous, current\n", ""),
    ("a waiting CPU idles two cycles at a time", "cpu.py", "        if self.waiting:\n            return 1",
     "        if self.waiting:\n            return 2"),
    ("a halted CPU idles two cycles at a time", "cpu.py", "        if self.halted:\n            return 1",
     "        if self.halted:\n            return 2"),
    ("irq2 outranks IRQ1", "cpu.py", "        if self.irq:\n            return VECTOR_IRQ\n        return self.irq2",
     "        if self.irq2 is not None:\n            return self.irq2\n        return VECTOR_IRQ if self.irq else None"),
    ("the MC6803's CPX as the MC6800's", "cpu.py", "    _CPX_SETS_CARRY = True", "    _CPX_SETS_CARRY = False"),
    ("the MC6803's CLI rule the MC6800's", "cpu.py", "    _CLI_DELAY_NEEDS_ODD_OPCODE = False",
     "    _CLI_DELAY_NEEDS_ODD_OPCODE = True"),
    ("D written to A alone", "cpu.py", "        self.B = value & 0xFF", "        pass"),
    # -- save states
    ("restore drops the TAP delay", "cpu.py", "        self._irq_inhibit = state.irq_inhibit\n", ""),
    ("restore drops the NMI latch", "cpu.py", "        self._nmi_pending = state.nmi_pending\n", ""),
    ("restore drops the NMI level", "cpu.py", "        self._nmi_previous = state.nmi_previous\n", ""),
    ("restore drops WAI", "cpu.py", "        self.waiting = state.waiting\n", ""),
    ("restore drops HCF", "cpu.py", "        self.halted = state.halted\n", ""),
    ("restore drops irq2", "cpu.py", "            self.irq2 = state.irq2\n", "            pass\n"),
    ("restore drops the last opcode", "cpu.py", "        self._opcode = state.opcode\n", ""),
    ("restore drops the opcode before it", "cpu.py", "        self._previous_opcode = state.previous_opcode\n", ""),
    ("an MC6800 takes a state with irq2", "cpu.py", 'if state.irq2 is not None and not hasattr(self, "irq2"):',
     "if False:"),
    # -- the opcode map
    ("ROLA one cycle long", "_dispatch.py", '0x49: ("rola", None, 2, 2)', '0x49: ("rola", None, 3, 2)'),
    ("the MC6803's BSR at the MC6800's cost", "_dispatch.py", '0x8D: ("bsr", None, 8, 6)', '0x8D: ("bsr", None, 8, 8)'),
    ("ANDB extended acts on A", "_dispatch.py", '0xF4: ("andb", "ext", 4, 4)', '0xF4: ("anda", "ext", 4, 4)'),
    ("LDS direct reads extended", "_dispatch.py", '0x9E: ("lds", "dir", 4, 4)', '0x9E: ("lds", "ext", 4, 4)'),
    ("MUL on the MC6800 too", "_dispatch.py", '0x3D: ("mul", None, None, 10)', '0x3D: ("mul", None, 10, 10)'),
    # -- the undocumented set
    ("$DD does not halt", "_undocumented.py", "0x9D, 0xDD, 0xFD, 0xCD, 0xED})", "0x9D, 0xFD, 0xCD, 0xED})"),
    ("$14 is OR", "_undocumented.py", "self.A &= self.B", "self.A |= self.B"),
    ("measured stores have no hole", "_undocumented.py", "        target = (self.PC + 1) & 0xFFFF",
     "        target = self.PC"),
    ("measured STX is three bytes", "_undocumented.py", "self.PC = (self.PC + 1 + width // 8) & 0xFFFF",
     "self.PC = (self.PC + 2) & 0xFFFF"),
    ("measured STS costs 4", "_undocumented.py", '0x8F: (_store_immediate("SP", 16), 5)',
     '0x8F: (_store_immediate("SP", 16), 4)'),
    ("a trap leaves PC past the opcode", "_undocumented.py", "        self.PC = address\n", ""),
    ("mame: STAA # one cycle short", "_undocumented.py",
     '        0x87: ("staa", "imm8", 3),\n        0x8F: ("sts", "imm16", 4)',
     '        0x87: ("staa", "imm8", 2),\n        0x8F: ("sts", "imm16", 4)'),
    ("mame: $CC two bytes on the MC6800", "_undocumented.py", "(0x71, 0x72, 0x75, 0x7B, 0xB3, 0xCC, 0xCD, 0xF3, 0xFC, 0xFD), 3)",
     "(0x71, 0x72, 0x75, 0x7B, 0xB3, 0xCD, 0xF3, 0xFC, 0xFD), 3)"),
    ("mame: illegal opcodes cost 5", "_undocumented.py", "MAME_ILLEGAL_CYCLES = 4", "MAME_ILLEGAL_CYCLES = 5"),
)  # fmt: skip

#: Faults no test can notice, each with the reason.
EQUIVALENT: dict[str, str] = {}

#: Faults the quick suite is known to miss, each with what would catch it.
EXPECTED_MISSED: dict[str, str] = {}


def make_copy(parent: Path, fault: tuple[str, str, str, str] | None) -> Path:
    """The files the quick suite needs, with ``fault`` put in."""
    tree = parent / "tree"
    ignore = shutil.ignore_patterns("__pycache__", "vectors")
    shutil.copytree(PACKAGE, tree / "src" / "m6800_python", ignore=ignore)
    for name in COPIED:
        shutil.copytree(ROOT / name, tree / name, ignore=ignore)
    for path in ROOT.iterdir():
        if path.is_file() and path.suffix in (".md", ".toml"):
            shutil.copy(path, tree / path.name)
    if fault is not None:
        _, file, old, new = fault
        target = tree / "src" / "m6800_python" / file
        text = target.read_text(encoding="utf-8")
        target.write_text(text.replace(old, new), encoding="utf-8")
    return tree


def judge(fault: tuple[str, str, str, str] | None, timeout: float) -> tuple[str, list[str]]:
    """("passed" | "caught" | "timeout" | "no verdict", the test files that failed)."""
    with tempfile.TemporaryDirectory(prefix="m6800-fault-") as tmp:
        tree = make_copy(Path(tmp), fault)
        env = dict(os.environ, PYTHONPATH=str(tree / "src"), PYTHONDONTWRITEBYTECODE="1")
        probe = "import m6800_python; print(m6800_python.__file__)"
        where = subprocess.run(
            [sys.executable, "-c", probe], cwd=tree, env=env, capture_output=True, text=True
        )
        if where.returncode == 0 and str(tree) not in where.stdout:
            return "no verdict", [f"the copy is not what is imported: {where.stdout.strip()}"]
        command = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--tb=no"]
        try:
            result = subprocess.run(
                command, cwd=tree, env=env, capture_output=True, text=True, timeout=timeout
            )
        except subprocess.TimeoutExpired:
            return "timeout", []
        files = re.findall(r"^(?:FAILED|ERROR) tests/(\w+\.py)", result.stdout, re.MULTILINE)
        if result.returncode == 0:
            return "passed", []
        if files and result.returncode in (1, 2):
            return "caught", sorted(set(files))
        return "no verdict", (result.stdout + result.stderr).strip().splitlines()[-3:]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--only", default="", help="only the faults whose name holds this text")
    parser.add_argument("--timeout", type=float, default=300, help="seconds for one fault")
    args = parser.parse_args()

    names = [fault[0] for fault in FAULTS]
    stale = [f"two faults are called {name!r}" for name in set(names) if names.count(name) > 1]
    listed = [*EQUIVALENT, *EXPECTED_MISSED]
    stale += [f"no fault is called {name!r}" for name in listed if name not in names]
    for name, file, old, new in FAULTS:
        count = (PACKAGE / file).read_text(encoding="utf-8").count(old)
        if count != 1 or old == new:
            stale.append(f"{name!r}: its text is in {file} {count} times, not once")
    if stale:
        print("\n".join(stale))
        return 2

    outcome, detail = judge(None, args.timeout)
    if outcome != "passed":
        print(f"the unbroken copy: {outcome} {detail}")
        return 2
    print("the unbroken copy passes", flush=True)

    chosen = [fault for fault in FAULTS if args.only in fault[0]]
    caught, wrong, unjudged = 0, [], []
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        verdicts = pool.map(lambda fault: judge(fault, args.timeout), chosen)
        for (name, *_), (outcome, detail) in zip(chosen, verdicts, strict=True):
            note = ", ".join(detail)
            if outcome in ("caught", "timeout"):
                caught += 1
                if name in listed:
                    wrong.append(f"{name}: listed as not noticed, but caught")
            elif outcome == "passed":
                note = EQUIVALENT.get(name) or EXPECTED_MISSED.get(name) or "NOT NOTICED"
                if name not in listed:
                    wrong.append(f"{name}: not noticed")
            else:
                unjudged.append(f"{name}: {note}")
            label = {"passed": "missed"}.get(outcome, outcome)
            print(f"{label:10} {name}: {note}", flush=True)
    print(
        f"{len(chosen)} faults: {caught} caught, "
        f"{sum(fault[0] in EQUIVALENT for fault in chosen)} equivalent, "
        f"{sum(fault[0] in EXPECTED_MISSED for fault in chosen)} known misses"
    )
    for line in wrong + unjudged:
        print(f"  {line}")
    if unjudged:
        return 2
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
