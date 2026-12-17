"""Text extraction from XML, configured by a profile.

`extract_xml(source, rules)` walks an element tree in document order and
returns its text with a space at the edges of every block element and every
spaced element. Elements are matched by local name, so the namespace of a
document (USLM 1.x, USLM 2.x, XHTML tables inside either) does not matter.

The extracted string still carries the source's own whitespace and
punctuation; `norm.normalize` makes it canonical.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from typing import Any, Union

Source = Union[str, bytes, Any]
"""XML as text or bytes, or an element of `xml.etree.ElementTree` or lxml."""


@dataclass(frozen=True)
class XmlRules:
    """Which elements an extraction leaves out, and where it puts spaces.

    `skip`: elements whose whole subtree is left out. The text after the
    element (its tail) is kept.
    `skip_classes`: (element, class) pairs left out the same way, for an
    element that is only sometimes apparatus, such as a footnote reference
    mark `<ref class="footnoteRef">`.
    `blocks`: elements that start and end on a space.
    `contextual`: members of `blocks` that count as inline when text sits
    directly beside them, such as a short quotation inside a sentence.
    `spaced`: elements that also start and end on a space: designators,
    headings and table cells.
    """

    skip: frozenset[str]
    blocks: frozenset[str]
    spaced: frozenset[str] = field(default_factory=frozenset)
    contextual: frozenset[str] = field(default_factory=frozenset)
    skip_classes: frozenset[tuple[str, str]] = field(default_factory=frozenset)


def local_name(tag: object) -> str | None:
    """The local part of an element's tag; None for a comment or processing
    instruction."""
    if not isinstance(tag, str):
        return None
    return tag.rsplit("}", 1)[-1]


def parse(source: Source) -> Any:
    """An element from XML text or bytes; an element is returned as it is."""
    if isinstance(source, bytes):
        return ET.fromstring(source)
    if isinstance(source, str):
        return ET.fromstring(source.encode("utf-8"))
    return source


def extract_xml(source: Source, rules: XmlRules) -> str:
    """The text of `source` under `rules`, before normalization."""
    root = parse(source)
    parts: list[str] = []
    _walk(root, None, rules, parts)
    return "".join(parts)


def _skipped(element: Any, local: str, rules: XmlRules) -> bool:
    if local in rules.skip:
        return True
    if rules.skip_classes:
        classes = (element.get("class") or "").split()
        return any((local, c) in rules.skip_classes for c in classes)
    return False


def _beside_text(element: Any, parent: Any) -> bool:
    """Whether non-whitespace text sits directly before or after `element`."""
    if (element.tail or "").strip():
        return True
    if parent is None:
        return False
    before = parent.text
    for child in parent:
        if child is element:
            break
        before = child.tail if isinstance(child.tag, str) else (before or "") + (child.tail or "")
    return bool((before or "").strip())


def _walk(element: Any, parent: Any, rules: XmlRules, parts: list[str]) -> None:
    local = local_name(element.tag)
    if local is None or _skipped(element, local, rules):
        return
    edge = local in rules.spaced or (
        local in rules.blocks
        and not (local in rules.contextual and _beside_text(element, parent))
    )
    if edge:
        parts.append(" ")
    if element.text:
        parts.append(element.text)
    for child in element:
        _walk(child, element, rules, parts)
        if child.tail:
            parts.append(child.tail)
    if edge:
        parts.append(" ")
