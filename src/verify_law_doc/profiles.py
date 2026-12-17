"""Named, versioned profiles: how text is taken from a kind of document.

A profile pairs extraction rules with a normalization. Its name goes into
every fingerprint record, and a profile never changes once published: a
change of rules is a new name (`usc-text-v2`). The written specification of
each profile is `profiles/{name}.md` in this repository, with its test
vectors beside it.
"""

from __future__ import annotations

from dataclasses import dataclass

from verify_law_doc import norm
from verify_law_doc.extract import XmlRules

# The provision ladder, the leaf text carriers, list and table markup of both
# USLM generations, the structural levels and the section itself.
_USLM_BLOCKS = frozenset(
    {
        "section",
        "subsection",
        "paragraph",
        "subparagraph",
        "clause",
        "subclause",
        "item",
        "subitem",
        "subsubitem",
        "level",
        "chapeau",
        "content",
        "continuation",
        "proviso",
        "p",
        "list",
        "listItem",
        "listContent",
        "layout",
        "header",
        "row",
        "table",
        "caption",
        "tr",
        "br",
        "quotedContent",
        "title",
        "subtitle",
        "chapter",
        "subchapter",
        "part",
        "subpart",
        "division",
        "subdivision",
        "article",
        "subarticle",
    }
)


@dataclass(frozen=True)
class Profile:
    name: str
    norm: str
    xml: XmlRules | None
    spec: str
    """Path of the written specification in this repository."""


USC_TEXT_V1 = Profile(
    name="usc-text-v1",
    norm=norm.NAME,
    xml=XmlRules(
        skip=frozenset(
            {
                "sourceCredit",
                "notes",
                "note",
                "footnote",
                "toc",
                "meta",
                "docNumber",
                "docPublicationName",
            }
        ),
        skip_classes=frozenset({("ref", "footnoteRef")}),
        blocks=_USLM_BLOCKS,
        contextual=frozenset({"quotedContent"}),
        spaced=frozenset({"num", "heading", "column", "td", "th"}),
    ),
    spec="profiles/usc-text-v1.md",
)

PROFILES: dict[str, Profile] = {p.name: p for p in (USC_TEXT_V1,)}


def get(name: str) -> Profile:
    try:
        return PROFILES[name]
    except KeyError:
        raise KeyError(f"unknown profile {name!r}; known: {', '.join(sorted(PROFILES))}") from None
