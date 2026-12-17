"""Write profiles/usc-text-v1.vectors.json, the test vectors of the profile.

Each synthetic case below states its expected canonical text by hand. The
script stops if the implementation disagrees, so the vectors record the
specification and the implementation is tested against it. The cases read
from profiles/usc-text-v1.fixtures/ are real sections of the Code, and their
canonical text is the implementation's output, read and checked when the
fixture was added.

    python3 scripts/make_vectors.py          write the file
    python3 scripts/make_vectors.py --check  exit 1 if the file is out of date
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from verify_law_doc import canonical_text, canonical_xml, digest  # noqa: E402

PROFILE = "usc-text-v1"
OUT = ROOT / "profiles" / f"{PROFILE}.vectors.json"
FIXTURES = ROOT / "profiles" / f"{PROFILE}.fixtures"

U1 = 'xmlns="http://xml.house.gov/schemas/uslm/1.0"'
U2 = 'xmlns="http://schemas.gpo.gov/xml/uslm"'
LEAD_IN = (
    "In determining the meaning of any Act of Congress, unless the context "
    "indicates otherwise-words importing the singular include and apply to "
    "several persons, parties, or things;"
)

# (name, kind, input, expected canonical text)
CASES: list[tuple[str, str, str, str]] = [
    # The four inputs of the recommendation's test run on 1 U.S.C. 1.
    (
        "lead-in, as rendered from USLM: em dash and a line break",
        "text",
        "In determining the meaning of any Act of Congress, unless the context indicates "
        "otherwise\u2014\nwords importing the singular include and apply to several persons, "
        "parties, or things;",
        LEAD_IN,
    ),
    (
        "lead-in, as copied from HTML: no-break space and a spaced en dash",
        "text",
        "In determining the meaning of any Act of Congress, unless the context indicates "
        "otherwise\u00a0\u2013 words importing the singular include and apply to several "
        "persons, parties, or things;",
        LEAD_IN,
    ),
    (
        "lead-in, as plain text: double hyphen, tab and double space",
        "text",
        "In determining the meaning of any Act of Congress, unless the context indicates "
        "otherwise -- words\timporting the  singular include and apply to several persons, "
        "parties, or things;",
        LEAD_IN,
    ),
    (
        "lead-in with one word changed",
        "text",
        LEAD_IN.replace("several", "all"),
        LEAD_IN.replace("several", "all"),
    ),
    # One rule at a time.
    ("curly double quotes", "text", "the words \u201cinsane\u201d", 'the words "insane"'),
    ("curly apostrophe", "text", "the Secretary\u2019s duties", "the Secretary's duties"),
    ("low and reversed quotes", "text", "\u201ea\u201f \u201ab\u201b", "\"a\" 'b'"),
    ("prime and double prime", "text", "5\u2032 and 6\u2033", "5' and 6\""),
    ("soft hyphen inside a word", "text", "enforce\u00adment", "enforcement"),
    ("zero-width space and byte-order mark", "text", "\ufeffsec\u200btion", "section"),
    ("ligature", "text", "\ufb01rearm", "firearm"),
    ("full-width letters", "text", "\uff21\uff23\uff34", "ACT"),
    ("superscript digit folds to a digit", "text", "section 1\u00b2", "section 12"),
    ("minus sign", "text", "\u22125 degrees", "-5 degrees"),
    ("non-breaking hyphen", "text", "460l\u20113", "460l-3"),
    ("hyphen U+2010", "text", "co\u2010operative", "co-operative"),
    ("em dash between words", "text", "follows\u2014the", "follows-the"),
    ("spaced hyphen run", "text", "a - - b", "a-b"),
    ("line and paragraph separators", "text", "one\u2028two\u2029three", "one two three"),
    ("leading and trailing whitespace", "text", " \n\ttext\u00a0 \n", "text"),
    ("letter case is kept", "text", "The act", "The act"),
    ("serial comma is kept", "text", "a, b, and c", "a, b, and c"),
    ("other punctuation is kept", "text", "\u00a7 552(a)(1)(A); and", "\u00a7 552(a)(1)(A); and"),
    ("empty text", "text", "", ""),
    # XML extraction.
    (
        "designator and heading share the first line",
        "xml",
        f"<section {U1}><num>\u00a7 2.</num><heading>Test</heading>"
        "<content>Text.</content></section>",
        "\u00a7 2. Test Text.",
    ),
    (
        "inline reference adds no space",
        "xml",
        f"<section {U1}><num>\u00a7 2.</num><heading>Test</heading><content>See section "
        '<ref href="/us/usc/t1/s1">1</ref> of this title.</content></section>',
        "\u00a7 2. Test See section 1 of this title.",
    ),
    (
        "italic letter inside a section number",
        "xml",
        f"<section {U1}><content>section 460<i>l</i>\u20133</content></section>",
        "section 460l-3",
    ),
    (
        "footnote mark and USLM 1.x footnote are left out",
        "xml",
        f'<section {U1}><content>the Act<ref class="footnoteRef" idref="fn1">1</ref> of 1890'
        '<note type="footnote" id="fn1"><p><sup>1</sup> So in original.</p></note>'
        " applies.</content></section>",
        "the Act of 1890 applies.",
    ),
    (
        "footnote mark and USLM 2.x footnote are left out",
        "xml",
        f'<section {U2}><content>the Act<ref class="footnoteRef" idref="fn1">1</ref>'
        '<footnote id="fn1"><sup>1</sup> So in original.</footnote> of 1890 applies.'
        "</content></section>",
        "the Act of 1890 applies.",
    ),
    (
        "footnote mark with a second class",
        "xml",
        f'<section {U2}><content>text<ref class="footnoteRef other" idref="f">2</ref>.'
        "</content></section>",
        "text.",
    ),
    (
        "quotation inside a sentence is inline",
        "xml",
        f"<section {U1}><content>the term <quotedContent>\u201cpark\u201d</quotedContent>"
        " means</content></section>",
        'the term "park" means',
    ),
    (
        "quotation set apart is a block",
        "xml",
        f"<section {U1}><chapeau>is amended by adding:</chapeau><quotedContent>"
        "<p>\u201c(c) New text.\u201d</p></quotedContent></section>",
        'is amended by adding: "(c) New text."',
    ),
    (
        "headed subsection runs into its text",
        "xml",
        f"<section {U2}><subsection><num>(a)</num><heading>In general.\u2014</heading>"
        "<content>Text.</content></subsection></section>",
        "(a) In general.-Text.",
    ),
    (
        "table cells are separated",
        "xml",
        f'<section {U1}><content><table xmlns="http://www.w3.org/1999/xhtml">'
        "<tr><th>Year</th><th>Amount</th></tr><tr><td>2020</td><td>$5</td></tr>"
        "</table></content></section>",
        "Year Amount 2020 $5",
    ),
    (
        "source credit, notes and table of contents are left out",
        "xml",
        f"<section {U1}><num>\u00a7 9.</num><heading>H</heading><toc><tocItem>x</tocItem></toc>"
        "<content>Body.</content><sourceCredit>(Pub. L. 1\u20132.)</sourceCredit>"
        "<notes><note><p>A note.</p></note></notes></section>",
        "\u00a7 9. H Body.",
    ),
    (
        "text after a skipped element is kept",
        "xml",
        f"<section {U1}><content>before<note><p>aside</p></note>after</content></section>",
        "beforeafter",
    ),
]


def build() -> dict[str, object]:
    vectors: list[dict[str, str]] = []
    failures: list[str] = []
    for name, kind, source, expected in CASES:
        got = canonical_text(source) if kind == "text" else canonical_xml(source, PROFILE)
        if got != expected:
            failures.append(f"{name}: expected {expected!r}, got {got!r}")
        vectors.append(
            {"name": name, "kind": kind, "input": source, "canonical": got, "fingerprint": digest(got)}
        )
    for path in sorted(FIXTURES.glob("*.xml")):
        got = canonical_xml(path.read_bytes(), PROFILE)
        vectors.append(
            {
                "name": f"fixture {path.stem}",
                "kind": "xml",
                "file": f"{FIXTURES.name}/{path.name}",
                "canonical": got,
                "fingerprint": digest(got),
            }
        )
    if failures:
        raise SystemExit("\n".join(failures))
    return {"profile": PROFILE, "norm": "norm-v1", "vectors": vectors}


def main() -> int:
    text = json.dumps(build(), indent=2, ensure_ascii=False) + "\n"
    if "--check" in sys.argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            print(f"{OUT.relative_to(ROOT)} is out of date; run scripts/make_vectors.py")
            return 1
        return 0
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(json.loads(text)['vectors'])} vectors)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
