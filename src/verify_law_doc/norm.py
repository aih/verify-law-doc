"""Text normalization `norm-v1`: the character rules shared by every profile.

`normalize(text)` returns the canonical string a fingerprint is computed from.
The rules, in order:

1. Map single quotation marks and primes (U+2018, U+2019, U+201A, U+201B,
   U+2032, U+2035) to `'` and double ones (U+201C, U+201D, U+201E, U+201F,
   U+2033, U+2036) to `"`. This runs before NFKC, which would otherwise turn
   a double prime into two single primes.
2. Apply Unicode NFKC.
3. Delete format characters (general category Cf): soft hyphen, zero-width
   space, byte-order mark and the rest.
4. Map every dash (general category Pd) and the minus sign U+2212 to `-`.
5. Replace each run of whitespace with one space. Whitespace is the Unicode
   White_Space set, written out in `WHITESPACE` so the Python and JavaScript
   implementations use the same characters.
6. Replace each run of dashes and spaces that holds at least one dash with a
   single `-`.
7. Remove spaces at both ends.

Letter case and all other punctuation are kept.
"""

from __future__ import annotations

import re
import unicodedata

NAME = "norm-v1"

_SINGLE = "\u2018\u2019\u201a\u201b\u2032\u2035"
_DOUBLE = "\u201c\u201d\u201e\u201f\u2033\u2036"
QUOTES = {ord(c): "'" for c in _SINGLE} | {ord(c): '"' for c in _DOUBLE}

WHITESPACE = (
    "\t\n\u000b\u000c\r \u0085\u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000"
)
_WS_RUN = re.compile(f"[{WHITESPACE}]+")
_DASH_RUN = re.compile(r"[ \-]*-[ \-]*")


def _dash(char: str) -> str:
    if char == "\u2212" or unicodedata.category(char) == "Pd":
        return "-"
    return char


def normalize(text: str) -> str:
    """`text` under the rules of `norm-v1`."""
    text = text.translate(QUOTES)
    text = unicodedata.normalize("NFKC", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Cf")
    text = "".join(_dash(c) for c in text)
    text = _WS_RUN.sub(" ", text)
    text = _DASH_RUN.sub("-", text)
    return text.strip(" ")
