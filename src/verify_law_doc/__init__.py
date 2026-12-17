"""Fingerprints and verification records for legislative documents.

Phase 1 provides canonical text and SHA-256 fingerprints:

    from verify_law_doc import fingerprint_text, fingerprint_xml
    fingerprint_xml(section_xml)        # 'sha256:' + 64 hex digits
    fingerprint_text(copied_text)       # the same value for a faithful copy

See docs/plan.md for the layers that follow.
"""

from verify_law_doc.fingerprint import (
    PREFIX,
    canonical_text,
    canonical_xml,
    digest,
    fingerprint_text,
    fingerprint_xml,
)
from verify_law_doc.profiles import PROFILES, Profile

__all__ = [
    "PREFIX",
    "PROFILES",
    "Profile",
    "canonical_text",
    "canonical_xml",
    "digest",
    "fingerprint_text",
    "fingerprint_xml",
]

__version__ = "0.1.0"
