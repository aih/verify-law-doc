import json
import subprocess
import sys
from pathlib import Path

import pytest

from verify_law_doc import canonical_text, canonical_xml, digest, fingerprint_text, fingerprint_xml

ROOT = Path(__file__).resolve().parent.parent
PROFILES = ROOT / "profiles"
VECTORS = json.loads((PROFILES / "usc-text-v1.vectors.json").read_text(encoding="utf-8"))


def _input(vector: dict) -> str | bytes:
    if "file" in vector:
        return (PROFILES / vector["file"]).read_bytes()
    return vector["input"]


@pytest.mark.parametrize("vector", VECTORS["vectors"], ids=lambda v: v["name"])
def test_vector(vector: dict) -> None:
    source = _input(vector)
    if vector["kind"] == "text":
        canonical = canonical_text(source)
        assert fingerprint_text(source) == vector["fingerprint"]
    else:
        canonical = canonical_xml(source, VECTORS["profile"])
        assert fingerprint_xml(source, VECTORS["profile"]) == vector["fingerprint"]
    assert canonical == vector["canonical"]
    assert digest(canonical) == vector["fingerprint"]


def test_fingerprint_form() -> None:
    value = fingerprint_text("x")
    assert value.startswith("sha256:")
    assert len(value) == len("sha256:") + 64
    assert value == value.lower()


@pytest.mark.parametrize("script", ["make_vectors.py", "make_js_profiles.py"])
def test_generated_files_are_current(script: str) -> None:
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / script), "--check"], capture_output=True, text=True
    )
    assert result.returncode == 0, result.stdout


def test_lxml_element_gives_the_same_text() -> None:
    lxml = pytest.importorskip("lxml.etree")
    for vector in VECTORS["vectors"]:
        if vector["kind"] != "xml":
            continue
        source = _input(vector)
        data = source if isinstance(source, bytes) else source.encode("utf-8")
        assert canonical_xml(lxml.fromstring(data)) == vector["canonical"], vector["name"]
