# SPDX-License-Identifier: MIT
"""Fetch the pinned Motorola reference scans this project's documents cite.

These are the **datasheet-tier** sources: under this project's oracle-tier rule
(docs/validation.md) they are the judge for documented behaviour, because no
hardware-captured corpus exists for the 6800 family.  Every one is a bitsavers
scan of a Motorola publication; Motorola's copyright stands, the scans are
fetched for reference only, and nothing here is redistributed — the download
directory is gitignored.

    python scripts/fetch_reference_docs.py [--dest DIR] [--only SHORTNAME]

Each file is checked against the SHA-256 recorded below, which is also printed
in docs/validation.md.  A mismatch means bitsavers replaced the scan: do not
silently update the hash, record the change.

bitsavers.org refuses automated clients, so each scan is fetched from the Wayback
Machine's capture of its bitsavers URL (WAYBACK below); the Wayback CDX index,
checked 2026-12-07, gives each capture the same SHA-1 digest as the pinned bytes.
The original bitsavers URL is BASE + the document's path.
"""

from __future__ import annotations

import argparse
import hashlib
import time
import urllib.request
from pathlib import Path

BASE = "https://www.bitsavers.org/components/motorola/"  # original URLs, not fetched
#: Wayback capture of each document's bitsavers URL (copy host: archive.org).
WAYBACK = {
    "M68PRM": "20170925013342",
    "MCSDD": "20190127065621",
    "M6801RM": "20170925014544",
    "APPS": "20170925013242",
}


def copy_url(name: str) -> str:
    relative = DOCUMENTS[name][0]
    return f"https://web.archive.org/web/{WAYBACK[name]}id_/http://bitsavers.org/components/motorola/{relative}"


DOCUMENTS = {
    "M68PRM": (
        "6800/Motorola_M6800_Programming_Reference_Manual_M68PRM(D)_Nov76.pdf",
        "M6800 Programming Reference Manual, M68PRM(D), Nov 1976",
    ),
    "MCSDD": (
        "6800/MC6800_Microcomputer_System_Design_Data_1976.pdf",
        "MC6800 Microcomputer System Design Data, 1976 (contains the MC6800 data sheet)",
    ),
    "M6801RM": (
        "6801/MC6801RM_AD2_MC6801_Reference_Manual_May84.pdf",
        "MC6801 Reference Manual, MC6801RM/AD2, May 1984 (covers MC6801/68701/MC6803)",
    ),
    "APPS": (
        "6800/M6800_Microprocessor_Applications_Manual_1975.pdf",
        "M6800 Microprocessor Applications Manual, 1975",
    ),
}

# SHA-256 of each scan as fetched on 2026-09-12; recorded in docs/validation.md.
PINNED_SHA256 = {
    "M68PRM": "c2ca7c06d3eca33467aa11dab35cb65e3fe8a12f97c98007239ea3a45e379835",
    "MCSDD": "b6b7b88fcdc9dfc536e9898b7ae396cdc9cc328067c017749c891ad3e7eded8a",
    "M6801RM": "1b4a5b321664fb73e7a8b1e3ea042512ed673dc133dbc2b3a81fd5196622f075",
    "APPS": "d0131b26a2e353d86d5b719a9c57413fdeec3b521c9c24b136d64df8bd42234b",
}

# An honest, generic client name (no personal details); one request at a time, with a pause.
USER_AGENT = "reference-fetch/1.0 (one-time pin of public documents)"
PAUSE_SECONDS = 5


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def fetch(name: str, dest: Path) -> Path:
    title = DOCUMENTS[name][1]
    target = dest / f"{name}.pdf"
    if not target.exists():
        time.sleep(PAUSE_SECONDS)
        request = urllib.request.Request(copy_url(name), headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(request) as response, target.open("wb") as handle:
            while chunk := response.read(1024 * 1024):
                handle.write(chunk)
    digest = _sha256(target)
    expected = PINNED_SHA256[name]
    status = "ok" if digest == expected else ("UNPINNED" if expected == "REPLACE" else "MISMATCH")
    print(f"{name:<9} {target.stat().st_size:>10,} bytes  {digest}  {status}  {title}")
    if status == "MISMATCH":
        raise SystemExit(f"{name}: expected SHA-256 {expected}")
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dest", type=Path, default=Path(__file__).resolve().parents[1] / "reference"
    )
    parser.add_argument("--only", choices=sorted(DOCUMENTS))
    arguments = parser.parse_args()
    arguments.dest.mkdir(parents=True, exist_ok=True)
    for name in [arguments.only] if arguments.only else sorted(DOCUMENTS):
        fetch(name, arguments.dest)


if __name__ == "__main__":
    main()
