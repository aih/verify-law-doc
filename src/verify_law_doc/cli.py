"""`verify-law-doc`: fingerprint a file, or check it against a fingerprint.

    verify-law-doc fingerprint copy.txt
    verify-law-doc fingerprint section.xml --xml [--profile usc-text-v1]
    verify-law-doc canonical copy.txt
    verify-law-doc check copy.txt --expect sha256:…

`check` exits 0 on a match and 1 otherwise. A path of `-` reads standard input.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from verify_law_doc import fingerprint as fp
from verify_law_doc.profiles import PROFILES


def _read(path: str) -> bytes:
    return sys.stdin.buffer.read() if path == "-" else Path(path).read_bytes()


def _canonical(args: argparse.Namespace) -> str:
    data = _read(args.path)
    if args.xml:
        return fp.canonical_xml(data, args.profile)
    return fp.canonical_text(data.decode("utf-8"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="verify-law-doc", description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name, text in (
        ("fingerprint", "print the fingerprint of a file"),
        ("canonical", "print the canonical text of a file"),
        ("check", "compare a file's fingerprint with an expected value"),
    ):
        cmd = sub.add_parser(name, help=text)
        cmd.add_argument("path", help="a file, or - for standard input")
        cmd.add_argument("--xml", action="store_true", help="read the file as XML")
        cmd.add_argument("--profile", default="usc-text-v1", choices=sorted(PROFILES))
        if name == "check":
            cmd.add_argument("--expect", required=True, help="the expected sha256:… value")
    args = parser.parse_args(argv)

    canonical = _canonical(args)
    if args.command == "canonical":
        print(canonical)
        return 0
    value = fp.digest(canonical)
    if args.command == "fingerprint":
        print(value)
        return 0
    expected = args.expect.strip().lower()
    if value == expected:
        print(f"match {value}")
        return 0
    print(f"no match: computed {value}, expected {expected}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
