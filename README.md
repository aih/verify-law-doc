# verify-law-doc

Canonical text and SHA-256 fingerprints for legislative documents, with Python and JavaScript implementations that give the same answer.

A fingerprint identifies the exact words of a document. Two copies of a section of the U.S. Code have the same fingerprint when they hold the same words, numbers and punctuation, even if one came from XML and the other was copied from a web page with different spaces, dashes or quotation marks. A change of one word gives a different fingerprint.

This repository holds the shared core. Each site that publishes documents adds an adapter for its own collection; the first is the U.S. Code at [uscode.linkedlegislation.org](https://uscode.linkedlegislation.org) (`aih/uscode-redesign`). The plan for signed records and a public log is in [docs/plan.md](docs/plan.md).

## Profiles

A profile says how the text of one kind of document is extracted and normalized. Each has a written specification and test vectors.

| Profile | Documents | Specification |
| --- | --- | --- |
| `usc-text-v1` | A section of the U.S. Code in OLRC's USLM XML | [profiles/usc-text-v1.md](profiles/usc-text-v1.md) |

## Python

```
pip install "verify-law-doc @ https://github.com/aih/verify-law-doc/archive/COMMIT.tar.gz"
```

`COMMIT` is a full commit id. This repository uses SHA-256 commit ids, and pip and uv refuse a
`git+https` URL to it ("mismatched algorithms"), so install from the tarball.

```python
from verify_law_doc import fingerprint_text, fingerprint_xml

fingerprint_xml(section_xml)             # 'sha256:…' from a <section> element
fingerprint_text(copied_text)            # the same value for a faithful copy
```

The command line:

```
verify-law-doc fingerprint copy.txt
verify-law-doc fingerprint section.xml --xml
verify-law-doc canonical copy.txt
verify-law-doc check copy.txt --expect sha256:…
```

The package uses only the Python standard library. It accepts XML as text, bytes, or an element from `xml.etree.ElementTree` or lxml.

## JavaScript

The `js/` directory is an ES module with type declarations. It runs in browsers and in Node 20 or later, and uses the Web Crypto API for SHA-256.

```js
import { fingerprintText, fingerprintXml } from "verify-law-doc";

await fingerprintText(copiedText);
await fingerprintXml(sectionXml);                       // in a browser
await fingerprintXml(sectionXml, "usc-text-v1", { DOMParser });   // in Node, with @xmldom/xmldom
```

## Development

```
uv run --with pytest pytest          # Python tests
npm install && npm test              # JavaScript tests
python3 scripts/make_vectors.py      # rewrite the test vectors after changing a case
python3 scripts/make_js_profiles.py  # rewrite js/profiles.js after changing a profile
```

Both test suites run every vector in `profiles/`, and CI runs both. The repository uses Git's SHA-256 object format, so every commit id is a SHA-256 hash.
