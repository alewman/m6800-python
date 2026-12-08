#!/bin/sh
# SPDX-License-Identifier: MIT
# m6800-python: produce a MAME 0.285 instruction trace of a 6800-family CPU.
#
#   scripts/mame_trace.sh [game] [seconds] [tag] [workdir]
#
# Defaults: dragrace, 2 emulated seconds, :maincpu, ./mame-work.  Output in the
# work directory: <game>.trace (MAME's own disassembly) and error.log (the
# register log; see docs/mame-oracle.md for the column order).  ROMs are read
# in place with -rompath; nothing is copied and nothing is committed.
#
# Firmware is never disassembled or read (Aubrey 2026-12-07: system ROMs of
# computers, dedicated devices and arcade boards' MCU internal ROMs are run and
# observed only).  For the machines in FIRMWARE (an MCU's internal ROM, a home
# computer's ROM) MAME's disassembly goes to /dev/null and only error.log's
# registers reach the disk.  Game code (main, sound and pinball CPUs running a
# game's own ROMs) keeps <game>.trace for tests/test_disasm_mame.py.
set -eu
GAME=${1:-dragrace}
SECONDS_TO_RUN=${2:-2}
TAG=${3:-:maincpu}
WORK=${4:-mame-work}
MAME=${MAME:-mame}
ROMPATH=${ROMPATH:-${MAME_ROMPATH:-.}}
SCRIPT=$(cd "$(dirname "$0")" && pwd)/mame_trace.lua

FIRMWARE="bublbobl mc10"
TRACE_FILE="$GAME.trace"
case " $FIRMWARE " in *" $GAME "*) TRACE_FILE=/dev/null ;; esac

mkdir -p "$WORK"
cd "$WORK"
rm -f error.log "$GAME.trace"
M6800_TRACE_TAG="$TAG" M6800_TRACE_FILE="$TRACE_FILE" M6800_PRESS="${M6800_PRESS:-}" \
M6800_WATCH_READS="${M6800_WATCH_READS:-}" M6800_WATCH_WRITES="${M6800_WATCH_WRITES:-}" M6800_TYPE="${M6800_TYPE:-}" \
"$MAME" "$GAME" \
  -rompath "$ROMPATH" \
  -homepath "$PWD/mame-home" \
  -video none -sound none -nothrottle -noreadconfig -skip_gameinfo \
  -debug -debugger none -log \
  -seconds_to_run "$SECONDS_TO_RUN" \
  -autoboot_script "$SCRIPT"
echo "instruction lines: $(grep -cE '^[0-9A-F]+( [0-9A-F]+){6} [0-9]+$' error.log || true)"
