"""Fingerprints: `sha256:` and 64 lowercase hex digits of a canonical string."""

from __future__ import annotations

import hashlib

from verify_law_doc import norm, profiles
from verify_law_doc.extract import Source, extract_xml

PREFIX = "sha256:"


def digest(canonical: str) -> str:
    """The fingerprint of a string that is already canonical."""
    return PREFIX + hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def canonical_xml(source: Source, profile: str = "usc-text-v1") -> str:
    """The canonical text of an XML document or fragment under `profile`."""
    rules = profiles.get(profile).xml
    if rules is None:
        raise ValueError(f"profile {profile!r} has no XML rules")
    return norm.normalize(extract_xml(source, rules))


def fingerprint_xml(source: Source, profile: str = "usc-text-v1") -> str:
    """The fingerprint of an XML document or fragment under `profile`."""
    return digest(canonical_xml(source, profile))


def canonical_text(text: str) -> str:
    """The canonical form of plain text, such as text copied from a page."""
    return norm.normalize(text)


def fingerprint_text(text: str) -> str:
    """The fingerprint of plain text. For text copied from a page, PDF or
    e-mail, this equals `fingerprint_xml` of the source when the copy holds the
    same words, numbers and punctuation."""
    return digest(norm.normalize(text))
