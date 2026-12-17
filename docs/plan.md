# Implementation plan

This plan describes how we recommend building verification for legislative documents: first for sections of the U.S. Code, then for the Statutes at Large, bills and the Congressional Record. It is based on the recommendation "Validating United States Code sections" (17 December 2026), which proposed three layers used together:

1. A SHA-256 fingerprint of each document's normalized text.
2. A signed record for each version of a document, stating its fingerprint and the period it applies to.
3. An append-only public log of those records, with independent witnesses and timestamps.

The layers are built in that order. Each one is useful on its own, and each later layer builds on the one before it.

## Who signs

The recommendation was written for the Office of the Law Revision Council (OLRC) as publisher. OLRC publishes no checksums or signatures today. Until it does, the records are signed by the site that serves the text (for the U.S. Code, `uscode.linkedlegislation.org`), and each record says so:

- `issuer` names the site and `keyId` names the key.
- `source` names the file the text was read from (for the U.S. Code, the OLRC release-point zip), with its URL and SHA-256 digest. Anyone can download that file, extract the section, and recompute the fingerprint with the code in this repository, which checks the site's claim against OLRC directly.
- The verifier reports a match as "matches the text this site read from OLRC release point 119-73", naming the issuer.

The record format, the profiles and the log format are the ones the recommendation proposes for OLRC. If OLRC adopts them, its own records can be logged alongside the site's, and the verifier accepts either issuer from a published key list.

## Structure

The work is split into a shared core, in this repository, and one adapter per collection, in the repository of the site that serves it.

```
verify-law-doc (this repository)          adapters
  norm          text normalization         uscode-redesign    U.S. Code sections
  extract       XML text extraction        statutes-at-large  Statutes at Large sections
  profiles      rules per document type    (future)           bills
  fingerprint   canonical text and hash    (future)           Congressional Record
  record        record schema (phase 2)
  sign          signing (phase 2)
  log           log client (phase 3)
  verify        offline verifier
```

The core has no database, web framework or site code. It is published as a Python package and a JavaScript module from the same repository, and both pass the same test vectors.

An adapter does four things for its collection:

1. Lists the versions of each document: identifier, version key, source bytes, where the source came from, and the previous version.
2. Chooses the profile.
3. Stores the fingerprints and, from phase 2, the records.
4. Serves them through its API and pages.

Records from every adapter share one schema with a `docType` field, one signing key set per issuer, and one log, so a single verifier and one set of witnesses cover every collection.

| Adapter | Repository | Document | Version key | Source | Profile |
| --- | --- | --- | --- | --- | --- |
| U.S. Code | `aih/uscode-redesign` | Section (`/us/usc/t1/s1`) | Release point | OLRC USLM zip | `usc-text-v1` |
| Statutes at Large | `aih/statutes-at-large` | Law section (`/us/pl/81/740/s3`) | Volume and page | GPO USLM | `stat-text-v1` |
| Bills | future | Bill version (`/us/bill/119/hr/1/ih`) | Version code | GovInfo bill XML | `bill-text-v1` |
| Congressional Record | future | Granule | Issue date | GovInfo HTML or text | `crec-text-v1` |

### Profiles

A profile is a named pair of extraction rules and a normalization. Normalization (`norm-v1`) is shared by every profile: quotation marks, NFKC, format characters, dashes and whitespace. Extraction differs by document type: which elements are blocks, which are apparatus to leave out. A profile never changes once published; a change of rules is a new name, such as `usc-text-v2`.

Each profile has a written specification (`profiles/{name}.md`), test vectors (`profiles/{name}.vectors.json`) and, where useful, real documents as fixtures (`profiles/{name}.fixtures/`). The rules are written once, in `src/verify_law_doc/profiles.py`; `scripts/make_js_profiles.py` writes the JavaScript copy, and CI checks that the two are equal.

### Commit ids as references

This repository uses Git's SHA-256 object format. From phase 2, each record carries `profileCommit`, the commit that holds the profile's specification and vectors. A verifier can fetch the exact specification a fingerprint was computed under and check it by its hash.

## Phase 1: fingerprints

Phase 1 gives every section version a `sha256:` fingerprint of its canonical text. The fingerprint is shown on the section's page, returned by the API, and can be recomputed in the browser from pasted text.

### In this repository (done)

- `profiles/usc-text-v1.md`: the specification.
- `profiles/usc-text-v1.vectors.json`: 45 vectors. 36 synthetic cases test one rule each, with the expected canonical text written by hand; 9 are real sections of Titles 1 and 16 in both USLM generations.
- `src/verify_law_doc/`: the Python implementation and the `verify-law-doc` command.
- `js/`: the JavaScript implementation.
- Tests in both languages run every vector. CI runs both and checks that the generated files are current.

### In uscode-redesign (done in aih/uscode-redesign#151, ADR-0127 there)

1. **Storage.** `section_versions.text_fingerprint` holds the 32-byte digest, nullable, with an index, so a fingerprint can be looked up.
2. **Load.** The parser computes the fingerprint while the section is in hand, beside `text_hash`, and the loader writes it with each new version.
3. **Backfill.** `python -m ingest fingerprints` fills the column for existing versions, 2,000 at a time with a commit after each, so it can be resumed. The deploy script runs it on every deploy.
4. **API.**
   - The section answer has `text_fingerprint` and `fingerprint_profile`.
   - `GET /api/v1/fingerprints/{fingerprint}` lists every stored version with that fingerprint, with its first and last release point and how many release points publish it. A client checks a copy by sending only its fingerprint.
5. **Reader.**
   - A section page prints the fingerprint under the text with a "Check a copy" link.
   - `/app/verify` takes a paste of text or of USLM XML, and optionally a citation. The fingerprint is computed in the browser. With a citation, the page compares it with that section's fingerprint at the chosen release point. In every case it sends only the fingerprint to the lookup route and lists the matches.
6. **Parity.** `scripts/fingerprints.py` writes the Python fingerprints of the fixtures and samples to `docs/verification/`, and a Vitest test computes the JavaScript fingerprints and compares them. They agree on all 11,512 sections of the four samples.
7. **Documentation.** ADR-0127, a section of the user guide chapter "Checking this site" with three scenario tests, and the two verification artifacts.

### Dependencies

The site takes the core as a dependency pinned to a commit, by tarball URL (`https://github.com/aih/verify-law-doc/archive/COMMIT.tar.gz`) in both `pyproject.toml` and `frontend/package.json`. This repository uses SHA-256 commit ids, and uv and pip refuse a `git+https` URL to it. Publishing to PyPI and npm can follow once the interface settles.

### Done when

- Every vector passes in both languages. (Done.)
- The site's Python and JavaScript fingerprints agree on every section of the samples. (Done: 11,512 of 11,512.)
- The backfill leaves no version without a fingerprint. (Done on the development corpus; owed on the deployed box after the deploy.)
- The fingerprint of a section copied from the site's own page, and from the site's copy control, equals the fingerprint of its XML for every section in a sample of Title 1 and 500 sections across titles. The result is recorded in `docs/verification/`. (Owed: it needs a browser.)

### Findings

- **USLM generations.** Title 16 in the USLM 1.x and 2.x samples shares a fingerprint for 3,218 of the 4,996 identifiers in both. USLM 2.x writes a subsection heading in title case followed by `.—` ("In General.—"), where 1.x writes it in sentence case with nothing after it ("In general"). Ignoring case and `.—`, 4,808 of the 4,996 agree. The samples are from different release points, so some of the other 188 differ in their words. A title that OLRC moves from 1.x to 2.x would therefore get a new fingerprint for every section with a headed subsection. Before Phase 2 signs records, decide whether `usc-text-v2` should fold heading case and the `.—` separator, or whether a generation change is recorded as a new fingerprint version.
- **Footnotes.** The profile leaves footnotes out. A copy taken from the reader's page includes the footnote marker's digit, so it does not match. The site's copy control can be changed to produce the canonical text, or the reader can offer a "copy canonical text" action.

## Phase 2: signed records

Phase 2 signs one record for each fingerprint version of a section, and a closing record when a version ends. A fingerprint version is a run of consecutive release points with one fingerprint; a change to the notes alone starts no new fingerprint version.

### Record

```json
{
  "schema": "law-doc-record-v1",
  "docType": "usc-section",
  "issuer": "uscode.linkedlegislation.org",
  "keyId": "…",
  "kind": "open",
  "id": "/us/usc/t1/s1",
  "profile": "usc-text-v1",
  "profileCommit": "<SHA-256 commit id in aih/verify-law-doc>",
  "text": "sha256:…",
  "xml": "sha256:…",
  "status": null,
  "firstReleasePoint": "113-21",
  "firstCurrencyDate": "2013-07-18",
  "lastReleasePoint": null,
  "enactedBy": ["Pub. L. 112-231"],
  "start": null,
  "end": null,
  "source": {
    "url": "https://uscode.house.gov/download/releasepoints/us/pl/113/21/xml_usc01@113-21.zip",
    "sha256": "…",
    "file": "usc01.xml"
  },
  "prev": "sha256:<digest of the previous record for this section>"
}
```

Values above are placeholders.

- `schema`, `docType`, `issuer`, `keyId`, `kind`, `id`, `profile`, `profileCommit`, `text`, `xml`, `status`, `source` and `prev` are core fields every adapter sets.
- `firstReleasePoint`, `lastReleasePoint`, `firstCurrencyDate` and `enactedBy` are the U.S. Code adapter's fields. Other adapters declare their own per `docType`.
- `kind` is `open` for a new version and `close` for the record that sets `lastReleasePoint`, and `status` when a section is repealed, transferred or omitted.
- `start` and `end` are effective dates. The site has no source for them yet, so they stay null and the verifier reports publication windows.
- `xml` is the digest of the section element exactly as the site stores and serves it with `?format=xml`.
- `prev` chains each section's records, so a version cannot be removed without breaking the chain.

The record is serialized once (sorted keys, no extra whitespace, UTF-8) and stored as bytes. The signatures are detached and cover those bytes.

### Keys

| Key | Algorithm | Held in | Signs |
| --- | --- | --- | --- |
| Signing key A | ML-DSA-65 (FIPS 204) | AWS KMS | Records and log checkpoints |
| Signing key B | Ed25519 (FIPS 186-5) | AWS KMS | Records and log checkpoints |
| Root key | SLH-DSA or ML-DSA-87 | Offline machine | `keys.json` |

`keys.json` lists each signing key's id, algorithm, public key and validity period, signed by the root key. It is kept in this repository so its history is visible.

AWS KMS supports both signing algorithms (ML-DSA since June 2025, Ed25519 since November 2025). The site's instance role gets `kms:Sign` on those two keys only. A pilot on Title 1 measures the number of records per title and the signing cost before the full run.

### Publishing

- `python -m ingest verify-records --release <label>` writes the records for every version opened or closed at a release point, after each load. `--backfill` walks all release points in order.
- Records and signatures are stored on S3 and never rewritten.
- `GET /api/v1/records/{identifier}?release=&date=` returns a record and its signatures; `GET /api/v1/keys` returns `keys.json`.
- Section pages link the record (`<link rel="alternate" type="application/vnd.law-doc-record+json">`). The XML served with `?format=xml` stays exactly as OLRC published it, and names the record in a `Link` header.

### Verifier

`verify-law-doc check copy.txt --id /us/usc/t1/s1 --date 2020-01-01` fetches the record, or `--record r.json` works offline. It canonicalizes and hashes the text, compares the result with the record, checks both signatures against `keys.json`, checks `keys.json` against the root key, and reports the period. In Python, ML-DSA uses pyca `cryptography` 48 or later. In the browser, Ed25519 uses Web Crypto and ML-DSA-65 uses `@noble/post-quantum`, loaded only when signature checking is asked for.

### Done when

Every fingerprint version has an open record, every ended version has a closing record, each section's `prev` chain verifies, and the command-line verifier checks a sample of 1,000 records offline.

## Phase 3: transparency log

Phase 3 appends every signed record, from every adapter, to one public Merkle-tree log.

- **Software.** [Trillian Tessera](https://github.com/transparency-dev/tessera), writing C2SP `tlog-tiles` to S3, served as static files through Cloudflare. The core's `log` module is a client: it submits records and reads tiles and proofs.
- **Entries.** The exact record bytes from phase 2, hashed as RFC 9162 leaves.
- **Order.** The U.S. Code backfill appends records in release-point order, so the log follows the Code's history. Later adapters append after it.
- **Checkpoints.** One after each ingest run, signed in C2SP signed-note form with Ed25519 and an ML-DSA-65 signature alongside.
- **Timestamps.** Each checkpoint gets an RFC 3161 time-stamp token from an outside time-stamp authority. Backfilled records carry the date of the backfill: the log shows when the site made its statement.
- **Witnesses.** Checkpoints go to the public witness network (C2SP `tlog-witness`) from the start. Law libraries, the Library of Congress and GPO are invited to act as witnesses once the log has run for a few months.
- **Monitoring.** A job checks consistency between successive checkpoints and that every record the API serves is in the log, and alerts through the site's existing alarms.
- **Proof bundles.** `GET /api/v1/records/{identifier}?bundle=1` returns the record, its signatures, an inclusion proof, the checkpoint, witness signatures and the time-stamp token in one file, which the verifier checks offline.

Done when every phase 2 record is in the log, inclusion proofs verify for a sample of 1,000 records, consistency holds across all checkpoints, and at least one outside witness signs.

## Open questions

1. **Effective dates.** A source for the `start` and `end` effective dates (effective-date notes, the classification tables) is still to be found.
2. **Notes and source credits.** Whether they get their own profile (`usc-notes-v1`), and when.
3. **Root key algorithm.** AWS KMS offers ML-DSA and Ed25519. An SLH-DSA root key would be generated and kept on an offline machine with a library; ML-DSA-87 is the alternative.
4. **Checkpoint signatures.** The witness network checks Ed25519 signed notes. An ML-DSA-65 signature can sit alongside, and witnesses would leave it unchecked.
5. **Signing granularity.** Signing each record follows the recommendation. Signing only checkpoints would reduce KMS calls to one per ingest run, and records would then need a log proof to verify. The Title 1 pilot cost decides.
6. **Other collections.** Bills and the Congressional Record need their own extraction rules (bill headers and action lines; the Record's page headers and speaker labels), settled with test vectors when those adapters start.
7. **OLRC.** Whether to offer the specification and the log to OLRC, so its own records can be logged alongside the site's.

## References

- Uniform Law Commission, [Uniform Electronic Legal Material Act](https://swap.stanford.edu/was/20160311035101mp_/http://www.uniformlaws.org/shared/docs/electronic%20legal%20material/uelma_final_2011.pdf) (2011)
- OLRC, [USLM User Guide](https://usc-cdn.house.gov/download/resources/USLM-User-Guide.pdf)
- Unicode, [UAX #15: Unicode Normalization Forms](https://unicode.org/reports/tr15/)
- NIST, [Hash Functions](https://csrc.nist.gov/projects/hash-functions) (FIPS 180-4)
- NIST, [Digital Signatures](https://csrc.nist.gov/Projects/digital-signatures) (FIPS 204, FIPS 205) and [FIPS 186-5](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.186-5.pdf)
- AWS, [ML-DSA keys in AWS KMS](https://docs.aws.amazon.com/kms/latest/developerguide/mldsa.html) and [EdDSA in AWS KMS](https://aws.amazon.com/about-aws/whats-new/2025/11/aws-kms-edwards-curve-digital-signature-algorithm)
- pyca, [cryptography changelog](https://cryptography.io/en/latest/changelog/) (ML-DSA from 47.0.0)
- IETF, [RFC 9162: Certificate Transparency 2.0](https://www.rfc-editor.org/rfc/rfc9162.html) and [RFC 3161: Time-Stamp Protocol](https://www.rfc-editor.org/rfc/rfc3161.html)
- transparency-dev, [Tessera](https://github.com/transparency-dev/tessera) and [witness](https://github.com/transparency-dev/witness)
