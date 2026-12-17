from pathlib import Path

from verify_law_doc import fingerprint_text
from verify_law_doc.cli import main

FIXTURE = Path(__file__).resolve().parent.parent / "profiles" / "usc-text-v1.fixtures" / "t16-s42.xml"


def test_fingerprint_of_text(tmp_path: Path, capsys) -> None:
    path = tmp_path / "copy.txt"
    path.write_text("Words\u00a0denoting number", encoding="utf-8")
    assert main(["fingerprint", str(path)]) == 0
    assert capsys.readouterr().out.strip() == fingerprint_text("Words denoting number")


def test_canonical_of_xml(capsys) -> None:
    assert main(["canonical", "--xml", str(FIXTURE)]) == 0
    assert capsys.readouterr().out.startswith("\u00a7 42. Repealed.")


def test_check(tmp_path: Path, capsys) -> None:
    path = tmp_path / "copy.txt"
    path.write_text("abc", encoding="utf-8")
    assert main(["check", str(path), "--expect", fingerprint_text("abc")]) == 0
    assert main(["check", str(path), "--expect", fingerprint_text("abd")]) == 1
    assert "no match" in capsys.readouterr().out
