# SPDX-License-Identifier: MIT
"""Rules that scripts/seeded_faults.py showed no other test was checking (2026-12-23).

Each test here fails on at least one fault the quick suite used to let through.  The
rules are the core's as it stood; none was changed to write these.
"""

from __future__ import annotations

import pytest
from conftest import make

from m6800_python import CPUState

I, N, Z, V, C = 0x10, 0x08, 0x04, 0x02, 0x01


@pytest.mark.parametrize(
    ("value", "flags"),
    [(0x0000, Z), (0x0001, 0), (0x0080, 0), (0x0100, 0), (0x8000, N), (0x7FFF, 0)],
)
def test_ldd_std_flags_come_from_all_sixteen_bits(value: int, flags: int) -> None:
    # M6801RM pp. A-51, A-76: N from bit 15, Z from all sixteen, V cleared, C kept.
    cpu, bus = make("6803", [0xCC, value >> 8, value & 0xFF, 0xFD, 0x20, 0x00])
    for _ in range(2):  # LDD #value, then STD $2000
        cpu.CC = 0xC0 | (N | Z) ^ flags | V | C
        cpu.step()
        assert cpu.D == value and cpu.CC == 0xC0 | flags | C
    assert bus.word(0x2000) == value


def test_words_wrap_at_the_top_of_memory(part: str) -> None:
    cpu, bus = make(part, [0xFE, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF])  # LDX $FFFF; STX $FFFF
    bus.memory[0xFFFF], bus.memory[0x0000] = 0x12, 0x34
    cpu.step()
    assert cpu.X == 0x1234
    cpu.X = 0x5678
    cpu.step()
    assert bus.writes() == [(0xFFFF, 0x56), (0x0000, 0x78)]


def test_the_stack_pointer_wraps(part: str) -> None:
    cpu, bus = make(part, [0x36, 0x32])  # PSHA; PULA
    cpu.A, cpu.SP = 0x42, 0x0000
    cpu.step()
    assert bus.writes() == [(0x0000, 0x42)] and cpu.SP == 0xFFFF
    cpu.A = 0
    cpu.step()
    assert cpu.A == 0x42 and cpu.SP == 0x0000


def test_an_interrupt_ends_the_tap_delay(part: str) -> None:
    # The delay belongs to the instruction after TAP; an NMI taken there uses it up.
    # Nothing on the bus shows it (I is set in the handler), only the state does.
    cpu, bus = make(part, [0x06])
    bus.set_word(0xFFFC, 0x5000)
    cpu.step()
    assert cpu.capture_state().irq_inhibit
    cpu.pulse_nmi()
    assert cpu.step() == 12 and not cpu.capture_state().irq_inhibit


def test_reset_forgets_interrupt_state_and_leaves_the_registers(part: str) -> None:
    cpu, bus = make(part, [0x06])  # TAP
    bus.set_word(0xFFFE, 0xE000)
    bus.load(0xE000, [0x01, 0x01])
    cpu.B, cpu.X = 0x55, 0xBEEF
    cpu.step()
    cpu.pulse_nmi()  # an edge latched before the reset is lost
    cpu.nmi = True  # and a line held through it is no edge after it
    cpu.reset()
    assert not cpu.capture_state().irq_inhibit
    assert (cpu.B, cpu.X, cpu.SP) == (0x55, 0xBEEF, 0x01FF)
    assert cpu.step() == 2 and cpu.PC == 0xE001


def test_every_field_of_a_state_is_restored(part: str) -> None:
    # Each flag is set alone, on a CPU whose own value is the opposite.
    fields = ["irq", "nmi", "nmi_previous", "nmi_pending", "irq_inhibit", "waiting", "halted"]
    for name in fields:
        for value in (True, False):
            state = CPUState(
                a=0x12, b=0x34, x=0x5678, sp=0x9ABC, pc=0xDEF0, cc=0xEB, opcode=0x4C,
                previous_opcode=0x16, irq2=0xFFF4 if part == "6803" else None,
                **{other: (other == name) == value for other in fields},
            )  # fmt: skip
            cpu, _ = make(part)
            cpu.restore_state(state)
            assert cpu.capture_state() == state


@pytest.mark.parametrize(("opcode", "cycles"), [(0x87, 4), (0xC7, 4), (0x8F, 5), (0xCF, 5)])
def test_measured_store_immediate_cycles(opcode: int, cycles: int) -> None:
    # HYPOTHESIS: the direct-mode stores' counts; Wheeler gives none (_undocumented.py).
    cpu, _ = make("6800", [opcode, 0, 0, 0], undocumented="measured")
    assert cpu.step() == cycles


def test_every_length_of_mames_illegal_opcodes_on_the_6800() -> None:
    # MAME 0.285's m6800_insn[] (BSD-3-Clause, NOTICE.md): illegl2 and illegl3, by opcode.
    two = [0x61, 0x62, 0x65, 0x6B, 0x83, 0x93, 0xA3, 0xC3, 0xD3, 0xDC, 0xDD, 0xE3, 0xEC, 0xED]
    three = [0x71, 0x72, 0x75, 0x7B, 0xB3, 0xCC, 0xCD, 0xF3, 0xFC, 0xFD]
    for opcodes, length in ((two, 2), (three, 3)):
        for opcode in opcodes:
            cpu, _ = make("6800", [opcode], undocumented="mame")
            assert cpu.step() == 4 and cpu.PC == 0x1000 + length, hex(opcode)
